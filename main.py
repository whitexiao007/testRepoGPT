import os
from typing import List, Optional, Tuple
from fastapi import FastAPI, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
from youtube_transcript_api import (
    YouTubeTranscriptApi,
    TranscriptsDisabled,
    NoTranscriptFound,
    VideoUnavailable,
)

load_dotenv()

API_KEY = os.getenv("API_KEY")

# Proxy config (either single proxy or rotation list)
WEBPROXY_HOST = os.getenv("WEBPROXY_HOST")
WEBPROXY_PORT = os.getenv("WEBPROXY_PORT")
WEBPROXY_USER = os.getenv("WEBPROXY_USER") or os.getenv("WEBPROXY_USERNAME")
WEBPROXY_PASS = os.getenv("WEBPROXY_PASS") or os.getenv("WEBPROXY_PASSWORD")
WEBPROXY_ROTATION = os.getenv("WEBPROXY_ROTATION")  # "ip:port,ip:port,..."
ROTATION: List[Tuple[str, str]] = []
if WEBPROXY_ROTATION:
    for item in WEBPROXY_ROTATION.split(","):
        item = item.strip()
        if not item or ":" not in item:
            continue
        h, p = item.split(":", 1)
        ROTATION.append((h.strip(), p.strip()))

def build_proxy_url(host: str, port: str) -> str:
    if WEBPROXY_USER and WEBPROXY_PASS and host and port:
        return f"http://{WEBPROXY_USER}:{WEBPROXY_PASS}@{host}:{port}"
    return ""

def get_proxies_for_request():
    """
    Yields proxy dicts to try, then a direct connection.
    """
    # Single proxy first
    if WEBPROXY_HOST and WEBPROXY_PORT:
        proxy_url = build_proxy_url(WEBPROXY_HOST, WEBPROXY_PORT)
        if proxy_url:
            yield {"http": proxy_url, "https": proxy_url}
    # Rotation list next
    if ROTATION:
        for host, port in ROTATION:
            proxy_url = build_proxy_url(host, port)
            if proxy_url:
                yield {"http": proxy_url, "https": proxy_url}
    # Finally, direct (no proxy)
    yield None

app = FastAPI(
    title="YouTube Transcript API Wrapper",
    version="1.1.0",
    description="Fetch YouTube transcripts with optional Webshare proxy routing."
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class TranscriptRequest(BaseModel):
    videoId: str
    languages: Optional[List[str]] = None
    concat: bool = True

class TranscriptSegment(BaseModel):
    start: float
    duration: float
    text: str

class TranscriptResponse(BaseModel):
    videoId: str
    language: str
    translated: bool
    segments: List[TranscriptSegment]
    text: Optional[str] = None
    used_proxy: Optional[str] = None

def require_key(x_api_key: Optional[str]) -> None:
    if API_KEY and x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")

@app.get("/healthz")
def healthz():
    return {"ok": True}

@app.post("/transcript", response_model=TranscriptResponse)
def get_transcript(
    body: TranscriptRequest,
    x_api_key: Optional[str] = Header(default=None)
):
    require_key(x_api_key)

    video_id = body.videoId.strip()
    langs = body.languages or ["en"]

    last_error: Optional[Exception] = None
    used_proxy_url = None

    for proxies in get_proxies_for_request():
        try:
            raw = YouTubeTranscriptApi.get_transcript(video_id, languages=langs, proxies=proxies)
            list_info = YouTubeTranscriptApi.list_transcripts(video_id, proxies=proxies)

            chosen = None
            translated = False
            for code in langs:
                try:
                    chosen = list_info.find_transcript([code])
                    translated = False
                    break
                except Exception:
                    try:
                        chosen = list_info.find_transcript([code]).translate(code)
                        translated = True
                        break
                    except Exception:
                        pass
            if chosen is None:
                try:
                    chosen = next(iter(list_info))
                    translated = False
                except Exception:
                    pass

            language = getattr(chosen, "language_code", langs[0])

            segments = [TranscriptSegment(**s) for s in raw]
            text = "\\n".join(s.text for s in segments) if body.concat else None

            if proxies and isinstance(proxies, dict):
                used_proxy_url = proxies.get("http") or proxies.get("https")

            return TranscriptResponse(
                videoId=video_id,
                language=language,
                translated=translated,
                segments=segments,
                text=text,
                used_proxy=used_proxy_url
            )
        except TranscriptsDisabled as e:
            raise HTTPException(status_code=403, detail="Transcripts are disabled for this video.") from e
        except NoTranscriptFound as e:
            raise HTTPException(status_code=404, detail="No transcript found for this video.") from e
        except VideoUnavailable as e:
            raise HTTPException(status_code=404, detail="Video unavailable.") from e
        except Exception as e:
            last_error = e
            continue

    raise HTTPException(status_code=500, detail=str(last_error) if last_error else "Unknown error")
