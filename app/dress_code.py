from dataclasses import dataclass
from .models import FormalityLevel


@dataclass
class DressCodeProfile:
    label: str
    target_formality: FormalityLevel
    plain_language_guide: str


OCCASION_PROFILES: dict[str, DressCodeProfile] = {
    "job interview": DressCodeProfile(
        label="Business Casual to Business Professional",
        target_formality=FormalityLevel.BUSINESS_CASUAL,
        plain_language_guide=(
            "Aim for polished and intentional. If the company is traditional or finance/legal, "
            "lean Business Professional (tailored suit/blazer and dress shoes). For modern tech or "
            "creative offices, clean Business Casual (structured top, tailored trousers/chinos, neat shoes) "
            "usually hits the sweet spot without feeling stiff."
        ),
    ),
    "first day at work": DressCodeProfile(
        label="Smart to Business Casual",
        target_formality=FormalityLevel.BUSINESS_CASUAL,
        plain_language_guide=(
            "Start slightly neat rather than overly casual so you can read the room on day one. "
            "A clean button-down, knit top, or structured blouse paired with tailored pants or dark "
            "non-distressed bottoms keeps you comfortable while looking put-together."
        ),
    ),
    "wedding": DressCodeProfile(
        label="Cocktail / Semi-Formal (Verify Invite)",
        target_formality=FormalityLevel.FORMAL,
        plain_language_guide=(
            "Unless the invitation specifies black tie or beach casual, semi-formal or cocktail is "
            "the safest baseline. Choose neat, elevated pieces over everyday workwear or casual denim, "
            "and avoid outshining the couple or wearing overly casual footwear."
        ),
    ),
    "trip": DressCodeProfile(
        label="Travel-Ready Smart Casual",
        target_formality=FormalityLevel.SMART_CASUAL,
        plain_language_guide=(
            "Prioritize comfort for transit plus easy adaptability once you arrive. Layerable pieces "
            "and easy slip-on or supportive shoes make travel smoother while still looking intentional "
            "if you head straight to a meal or meeting."
        ),
    ),
}


def resolve_dress_code(occasion: str) -> DressCodeProfile:
    key = occasion.strip().lower()
    for pattern, profile in OCCASION_PROFILES.items():
        if pattern in key:
            return profile
    return DressCodeProfile(
        label="Smart Casual",
        target_formality=FormalityLevel.SMART_CASUAL,
        plain_language_guide=(
            f"For '{occasion}', smart casual is a reliable starting point—neater than everyday loungewear "
            "or gym clothes, while staying comfortable and adaptable to your personal style."
        ),
    )


def target_warmth_for_temp(temperature_f: int, condition: str) -> tuple[int, str]:
    cond = condition.strip().lower()
    if temperature_f <= 45:
        base_warmth = 5
        temp_note = f"{temperature_f}°F is cold—prioritize insulated or heavy layers."
    elif temperature_f <= 58:
        base_warmth = 4
        temp_note = f"{temperature_f}°F is brisk—a mid-weight layer or jacket is helpful."
    elif temperature_f <= 72:
        base_warmth = 3
        temp_note = f"{temperature_f}°F is mild—breathable base layers with an optional light layer work well."
    elif temperature_f <= 84:
        base_warmth = 2
        temp_note = f"{temperature_f}°F is warm—stick to lighter, breathable fabrics."
    else:
        base_warmth = 1
        temp_note = f"{temperature_f}°F is hot—keep fabrics lightweight and minimal."

    extra_notes: list[str] = []
    if "rain" in cond:
        extra_notes.append("rain is expected, so avoid suede/delicate finishes and consider water-resistant outer layers")
    if "wind" in cond:
        extra_notes.append("windy conditions favor snugger outer layers over loose/billowy ones")

    full_note = temp_note if not extra_notes else f"{temp_note} Also, {'; '.join(extra_notes)}."
    return base_warmth, full_note
