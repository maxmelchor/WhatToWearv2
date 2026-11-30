import json
from pathlib import Path
from typing import Any
from .models import ClothingItem, FeedbackEntry, SavedOutfit

DEFAULT_DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "wardrobe.json"

SEED_ITEMS: list[dict[str, Any]] = [
    {
        "id": "item-1",
        "name": "Crisp White Oxford Button-Down",
        "category": "top",
        "formality": 3,
        "warmth": 3,
        "colors": ["white"],
        "style_tags": ["classic", "minimalist"],
        "ai_confident": True,
    },
    {
        "id": "item-2",
        "name": "Charcoal Tailored Chinos",
        "category": "bottom",
        "formality": 3,
        "warmth": 3,
        "colors": ["charcoal"],
        "style_tags": ["classic", "minimalist"],
        "ai_confident": True,
    },
    {
        "id": "item-3",
        "name": "Dark Brown Leather Loafers",
        "category": "footwear",
        "formality": 4,
        "warmth": 3,
        "colors": ["brown"],
        "style_tags": ["classic"],
        "ai_confident": True,
    },
    {
        "id": "item-4",
        "name": "Navy Blazer",
        "category": "outerwear",
        "formality": 4,
        "warmth": 3,
        "colors": ["navy"],
        "style_tags": ["classic", "tailored"],
        "ai_confident": True,
    },
    {
        "id": "item-5",
        "name": "Olive Knit Polo",
        "category": "top",
        "formality": 2,
        "warmth": 2,
        "colors": ["olive"],
        "style_tags": ["relaxed", "modern"],
        "ai_confident": True,
    },
    {
        "id": "item-6",
        "name": "Light Gray Stretch Trousers",
        "category": "bottom",
        "formality": 3,
        "warmth": 2,
        "colors": ["gray"],
        "style_tags": ["minimalist", "relaxed"],
        "ai_confident": True,
    },
]


class ClosetStore:
    def __init__(self, path: Path = DEFAULT_DATA_PATH) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self._write({"wardrobe": SEED_ITEMS, "saved_outfits": [], "feedback": []})

    def _read(self) -> dict[str, Any]:
        return json.loads(self.path.read_text(encoding="utf-8"))

    def _write(self, payload: dict[str, Any]) -> None:
        self.path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def list_wardrobe(self) -> list[ClothingItem]:
        data = self._read()
        return [ClothingItem(**row) for row in data.get("wardrobe", [])]

    def add_item(self, item: ClothingItem) -> ClothingItem:
        data = self._read()
        wardrobe = data.get("wardrobe", [])
        wardrobe.append(item.model_dump())
        data["wardrobe"] = wardrobe
        self._write(data)
        return item

    def update_item_category(
        self,
        item_id: str,
        category: str,
        formality: int,
        warmth: int,
        style_tags: list[str],
    ) -> ClothingItem | None:
        data = self._read()
        for row in data.get("wardrobe", []):
            if row["id"] == item_id:
                row["category"] = category
                row["formality"] = formality
                row["warmth"] = warmth
                row["style_tags"] = style_tags
                row["ai_confident"] = True
                self._write(data)
                return ClothingItem(**row)
        return None

    def save_outfit(self, outfit: SavedOutfit) -> SavedOutfit:
        data = self._read()
        saved = data.get("saved_outfits", [])
        saved.append(outfit.model_dump())
        data["saved_outfits"] = saved
        self._write(data)
        return outfit

    def list_saved_outfits(self) -> list[SavedOutfit]:
        data = self._read()
        return [SavedOutfit(**row) for row in data.get("saved_outfits", [])]

    def record_feedback(self, entry: FeedbackEntry) -> FeedbackEntry:
        data = self._read()
        feedback = data.get("feedback", [])
        feedback.append(entry.model_dump())
        data["feedback"] = feedback
        self._write(data)
        return entry
