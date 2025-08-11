# YouTube Transcript REST API — Replit & Local Deployment

## Overview
FastAPI-based REST service that wraps `youtube-transcript-api` to fetch transcripts for a given YouTube video ID. It’s deployable on Replit or locally, and consumable by a ChatGPT Custom Action via an OpenAPI document.

## Goals
- Accept a video ID and return its transcript as structured segments and optional concatenated text.
- Support preferred-language ordering (e.g., `["en","zh-Hans","zh"]`).
- Provide simple API key auth via `X-API-Key` header (optional; can be disabled).
- Ship a ready-to-use OpenAPI spec for ChatGPT Custom Actions.
- Include health, CORS, basic error handling, and simple logging.

## Tech Stack
- Python 3.10+
- FastAPI + Uvicorn
- youtube-transcript-api
- Packaging: requirements.txt
- Config: .env (optional API_KEY and proxy settings)

## API Surface

### Endpoints

#### GET /healthz
Returns `{ "ok": true }` for liveness checks.

#### POST /transcript
**Body**:
```json
{
  "videoId": "yAV5idvaqCA",
  "languages": ["en", "zh-Hans", "zh"],
  "concat": true
}
```
**Headers**:
- `X-API-Key: <value>` (required if API_KEY set in env)

**200 Response**:
```json
{
  "videoId": "yAV5idvaqCA",
  "language": "en",
  "translated": false,
  "segments": [
    {"start": 0.06, "duration": 5.12, "text": "Welcome to the video..."}
  ],
  "text": "Welcome to the video...\n..."
}
```

**Error responses**:
- 401: `{"detail":"Invalid API key"}`
- 403: `{"detail":"Transcripts are disabled for this video."}`
- 404: `{"detail":"No transcript found for this video."}` or `{"detail":"Video unavailable."}`
- 500: `{"detail":"<internal message>"}`

## Request/Response Models

**TranscriptRequest**:
- `videoId`: `str`
- `languages`: `List[str] | None`
- `concat`: `bool` (default `True`)

**TranscriptResponse**:
- `videoId`: `str`
- `language`: `str`
- `translated`: `bool`
- `segments`: `List[{start: float, duration: float, text: str}]`
- `text`: `str | null`

## Security
- Optional **API key** via `X-API-Key`. If `API_KEY` exists in `.env`, enforce it; otherwise permit anonymous access.
- CORS: allow all origins for dev.

## Project Structure
```
/
├─ main.py
├─ openapi.json
├─ openapi_key.json
├─ requirements.txt
├─ .env.example
├─ README.md
└─ README2.md
```

## requirements.txt
```
fastapi
uvicorn[standard]
youtube-transcript-api
pydantic
python-dotenv
```

## Run locally
```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# copy .env.example to .env and edit values (optional)
cp .env.example .env

uvicorn main:app --host 0.0.0.0 --port 8000
```

## Sample Request (with API key if enabled)
```bash
curl -X POST "http://localhost:8000/transcript"   -H "Content-Type: application/json"   -H "X-API-Key: YOUR_KEY"   -d '{"videoId":"yAV5idvaqCA","languages":["en","zh"],"concat":true}'
```
