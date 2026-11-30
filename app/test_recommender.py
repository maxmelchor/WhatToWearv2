from pathlib import Path
from app.models import (
    ClothingCategory,
    ClothingItem,
    FeedbackEntry,
    FormalityLevel,
    OccasionRequest,
    SavedOutfit,
)
from app.recommender import generate_outfit_recommendations
from app.storage import ClosetStore


def sample_wardrobe() -> list[ClothingItem]:
    return [
        ClothingItem(
            id="t1",
            name="White Oxford Shirt",
            category=ClothingCategory.TOP,
            formality=FormalityLevel.BUSINESS_CASUAL,
            warmth=3,
            style_tags=["classic"],
        ),
        ClothingItem(
            id="b1",
            name="Navy Chinos",
            category=ClothingCategory.BOTTOM,
            formality=FormalityLevel.BUSINESS_CASUAL,
            warmth=3,
            style_tags=["classic"],
        ),
        ClothingItem(
            id="f1",
            name="Brown Loafers",
            category=ClothingCategory.FOOTWEAR,
            formality=FormalityLevel.BUSINESS_PROFESSIONAL,
            warmth=3,
            style_tags=["classic"],
        ),
        ClothingItem(
            id="u1",
            name="Mystery Jacket",
            category=ClothingCategory.UNCLASSIFIED,
            formality=FormalityLevel.SMART_CASUAL,
            warmth=3,
            ai_confident=False,
        ),
    ]


def test_job_interview_recommendation_and_unclassified_flag():
    req = OccasionRequest(
        occasion="job interview",
        location="San Antonio, TX",
        temperature_f=70,
        weather_condition="clear",
    )
    res = generate_outfit_recommendations(sample_wardrobe(), req)
    assert len(res.outfits) >= 1
    assert "Business" in res.expected_formality
    assert res.missing_item_guidance is not None
    assert "1 item(s)" in res.missing_item_guidance


def test_manual_categorization_and_save_feedback(tmp_path: Path):
    store = ClosetStore(path=tmp_path / "test_closet.json")
    item = ClothingItem(
        id="mystery-1",
        name="Unlabeled Overshirt",
        category=ClothingCategory.UNCLASSIFIED,
        ai_confident=False,
    )
    store.add_item(item)

    updated = store.update_item_category(
        item_id="mystery-1",
        category="outerwear",
        formality=3,
        warmth=3,
        style_tags=["relaxed"],
    )
    assert updated is not None
    assert updated.category == ClothingCategory.OUTERWEAR
    assert updated.ai_confident is True

    saved = store.save_outfit(
        SavedOutfit(id="save-1", occasion="first day at work", title="Clean Start", item_ids=["mystery-1"])
    )
    assert saved.id == "save-1"

    fb = store.record_feedback(
        FeedbackEntry(
            occasion="first day at work",
            outfit_option_number=1,
            accepted_outfit=True,
            felt_appropriately_dressed=True,
            flagged_inaccurate=False,
        )
    )
    assert fb.accepted_outfit is True
