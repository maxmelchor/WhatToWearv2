from enum import Enum
from typing import Literal, Optional
from pydantic import BaseModel, Field


class ClothingCategory(str, Enum):
    TOP = "top"
    BOTTOM = "bottom"
    OUTERWEAR = "outerwear"
    FOOTWEAR = "footwear"
    DRESS_OR_SUIT = "dress_or_suit"
    ACCESSORY = "accessory"
    UNCLASSIFIED = "unclassified"


class FormalityLevel(int, Enum):
    CASUAL = 1
    SMART_CASUAL = 2
    BUSINESS_CASUAL = 3
    BUSINESS_PROFESSIONAL = 4
    FORMAL = 5


class ClothingItem(BaseModel):
    id: str
    name: str
    category: ClothingCategory = ClothingCategory.UNCLASSIFIED
    formality: FormalityLevel = FormalityLevel.SMART_CASUAL
    warmth: int = Field(default=2, ge=1, le=5, description="1=very light/hot weather, 5=heavy/cold weather")
    colors: list[str] = Field(default_factory=list)
    style_tags: list[str] = Field(default_factory=list)
    photo_ref: Optional[str] = None
    ai_confident: bool = True


class ManualCategoryUpdate(BaseModel):
    category: ClothingCategory
    formality: FormalityLevel
    warmth: int = Field(default=2, ge=1, le=5)
    style_tags: list[str] = Field(default_factory=list)


class OccasionRequest(BaseModel):
    occasion: str = Field(..., examples=["job interview", "wedding", "first day at work", "trip"])
    location: str = Field(..., examples=["Austin, TX"])
    temperature_f: int = Field(..., examples=[72])
    weather_condition: str = Field(default="clear", examples=["clear", "rain", "windy", "hot", "cold"])
    preferred_style: Optional[str] = Field(default=None, examples=["minimalist", "classic", "relaxed"])
    notes: Optional[str] = None


class OutfitSuggestion(BaseModel):
    option_number: int
    title: str
    items: list[ClothingItem]
    why_it_works: str
    comfort_and_flexibility_note: str


class RecommendationResponse(BaseModel):
    occasion: str
    location: str
    expected_formality: str
    dress_code_explanation: str
    weather_adjustment_summary: str
    outfits: list[OutfitSuggestion]
    missing_item_guidance: Optional[str] = None


class FeedbackEntry(BaseModel):
    occasion: str
    outfit_option_number: Optional[int] = None
    accepted_outfit: bool
    felt_appropriately_dressed: Optional[bool] = None
    flagged_inaccurate: bool = False
    comment: Optional[str] = None


class SavedOutfit(BaseModel):
    id: str
    occasion: str
    title: str
    item_ids: list[str]
