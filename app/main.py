from fastapi import FastAPI, HTTPException
from .models import (
    ClothingItem,
    FeedbackEntry,
    ManualCategoryUpdate,
    OccasionRequest,
    RecommendationResponse,
    SavedOutfit,
)
from .recommender import generate_outfit_recommendations
from .storage import ClosetStore

app = FastAPI(title="What To Wear MVP", version="0.1.0")
store = ClosetStore()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/wardrobe", response_model=list[ClothingItem])
def get_wardrobe() -> list[ClothingItem]:
    return store.list_wardrobe()


@app.post("/wardrobe", response_model=ClothingItem, status_code=201)
def add_wardrobe_item(item: ClothingItem) -> ClothingItem:
    return store.add_item(item)


@app.patch("/wardrobe/{item_id}/categorize", response_model=ClothingItem)
def manually_categorize_item(item_id: str, payload: ManualCategoryUpdate) -> ClothingItem:
    updated = store.update_item_category(
        item_id=item_id,
        category=payload.category.value,
        formality=int(payload.formality),
        warmth=payload.warmth,
        style_tags=payload.style_tags,
    )
    if not updated:
        raise HTTPException(status_code=404, detail="Clothing item not found")
    return updated


@app.post("/recommend", response_model=RecommendationResponse)
def recommend_outfits(request: OccasionRequest) -> RecommendationResponse:
    wardrobe = store.list_wardrobe()
    return generate_outfit_recommendations(wardrobe, request)


@app.post("/outfits/save", response_model=SavedOutfit, status_code=201)
def save_favorite_outfit(outfit: SavedOutfit) -> SavedOutfit:
    return store.save_outfit(outfit)


@app.get("/outfits/saved", response_model=list[SavedOutfit])
def get_saved_outfits() -> list[SavedOutfit]:
    return store.list_saved_outfits()


@app.post("/feedback", response_model=FeedbackEntry, status_code=201)
def submit_feedback(entry: FeedbackEntry) -> FeedbackEntry:
    return store.record_feedback(entry)

from fastapi.responses import FileResponse

@app.get("/")
def serve_ui() -> FileResponse:
    return FileResponse("static/index.html")
