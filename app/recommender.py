from itertools import product
from .dress_code import resolve_dress_code, target_warmth_for_temp
from .models import (
    ClothingCategory,
    ClothingItem,
    OccasionRequest,
    OutfitSuggestion,
    RecommendationResponse,
)


def _score_item(
    item: ClothingItem,
    target_formality: int,
    target_warmth: int,
    preferred_style: str | None,
) -> float:
    if item.category == ClothingCategory.UNCLASSIFIED:
        return -100.0

    formality_diff = abs(int(item.formality) - target_formality)
    warmth_diff = abs(item.warmth - target_warmth)

    score = 10.0 - (formality_diff * 2.5) - (warmth_diff * 1.5)
    if item.ai_confident:
        score += 1.0
    if preferred_style and preferred_style.lower() in [t.lower() for t in item.style_tags]:
        score += 2.0
    return score


def generate_outfit_recommendations(
    wardrobe: list[ClothingItem],
    request: OccasionRequest,
) -> RecommendationResponse:
    profile = resolve_dress_code(request.occasion)
    desired_warmth, weather_summary = target_warmth_for_temp(
        request.temperature_f, request.weather_condition
    )

    usable_items = [i for i in wardrobe if i.category != ClothingCategory.UNCLASSIFIED]
    unclassified_count = len(wardrobe) - len(usable_items)

    tops = [i for i in usable_items if i.category == ClothingCategory.TOP]
    bottoms = [i for i in usable_items if i.category == ClothingCategory.BOTTOM]
    footwear = [i for i in usable_items if i.category == ClothingCategory.FOOTWEAR]
    outerwear = [i for i in usable_items if i.category == ClothingCategory.OUTERWEAR]

    tops.sort(
        key=lambda x: _score_item(x, int(profile.target_formality), desired_warmth, request.preferred_style),
        reverse=True,
    )
    bottoms.sort(
        key=lambda x: _score_item(x, int(profile.target_formality), desired_warmth, request.preferred_style),
        reverse=True,
    )
    footwear.sort(
        key=lambda x: _score_item(x, int(profile.target_formality), desired_warmth, request.preferred_style),
        reverse=True,
    )
    outerwear.sort(
        key=lambda x: _score_item(x, int(profile.target_formality), desired_warmth, request.preferred_style),
        reverse=True,
    )

    candidates: list[tuple[float, list[ClothingItem], str]] = []
    seen_combos: set[tuple[str, ...]] = set()

    for top, bottom, shoe in product(tops[:4], bottoms[:4], footwear[:3]):
        combo_items = [top, bottom, shoe]
        combo_score = (
            _score_item(top, int(profile.target_formality), desired_warmth, request.preferred_style)
            + _score_item(bottom, int(profile.target_formality), desired_warmth, request.preferred_style)
            + _score_item(shoe, int(profile.target_formality), desired_warmth, request.preferred_style)
        )

        # Add outerwear if weather is cooler or condition suggests layering
        if desired_warmth >= 3 or "rain" in request.weather_condition.lower() or "wind" in request.weather_condition.lower():
            if outerwear:
                best_outer = outerwear[len(candidates) % len(outerwear)]
                combo_items.append(best_outer)
                combo_score += _score_item(
                    best_outer, int(profile.target_formality), desired_warmth, request.preferred_style
                )

        key = tuple(sorted(item.id for item in combo_items))
        if key in seen_combos:
            continue
        seen_combos.add(key)

        reason = (
            f"Combines {top.name} with {bottom.name} and {shoe.name}"
            + (f" + {combo_items[-1].name}" if len(combo_items) == 4 else "")
            + f" to fit a {profile.label.lower()} vibe in {request.location}."
        )
        candidates.append((combo_score, combo_items, reason))

    candidates.sort(key=lambda x: x[0], reverse=True)

    outfits: list[OutfitSuggestion] = []
    for idx, (_, items, reason) in enumerate(candidates[:3], start=1):
        outfits.append(
            OutfitSuggestion(
                option_number=idx,
                title=f"Option {idx}: {items[0].name} & {items[1].name}",
                items=items,
                why_it_works=reason,
                comfort_and_flexibility_note=(
                    "Treat this as a starting point—swap pieces or layers based on your comfort "
                    "and the exact vibe of the venue."
                ),
            )
        )

    guidance_parts: list[str] = []
    if not outfits:
        guidance_parts.append(
            "Add at least one categorized top, bottom, and pair of shoes to generate full outfits from your closet."
        )
    if unclassified_count > 0:
        guidance_parts.append(
            f"{unclassified_count} item(s) in your closet still need manual categorization before they can be recommended."
        )

    return RecommendationResponse(
        occasion=request.occasion,
        location=request.location,
        expected_formality=profile.label,
        dress_code_explanation=profile.plain_language_guide,
        weather_adjustment_summary=weather_summary,
        outfits=outfits,
        missing_item_guidance=" ".join(guidance_parts) if guidance_parts else None,
    )
