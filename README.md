# What To Wear (MVP)

A Python + FastAPI MVP that helps users decide what to wear for an occasion using clothing already in their wardrobe, paired with plain-language dress code guidance and weather/location adjustments.

## Run Locally

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
