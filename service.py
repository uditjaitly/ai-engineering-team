"""
AI Engineering Team — FastAPI Microservice

Endpoints:
  POST /review          — Full synchronous review (waits for all 5 personas)
  POST /review/stream   — Server-Sent Events stream (tokens arrive in real-time)
  GET  /health          — Health check
  GET  /personas        — List available personas and their roles
"""

import json
import threading
import queue
from typing import Generator

from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from agents import PERSONAS
from team import run_team, PERSONA_ORDER, MODEL

app = FastAPI(
    title="AI Engineering Team",
    description="Multi-persona AI code review pipeline powered by Claude",
    version="1.0.0",
)


# --- Request / Response Models ---

class ReviewRequest(BaseModel):
    feature_request: str = Field(
        ...,
        min_length=10,
        max_length=2000,
        examples=["Build a rate-limiting middleware for our REST API using Redis"],
    )


class PersonaResult(BaseModel):
    persona: str
    name: str
    emoji: str
    response: str


class ReviewResponse(BaseModel):
    feature_request: str
    results: list[PersonaResult]


# --- Helpers ---

def _build_results(feature_request: str, raw: dict[str, str]) -> list[PersonaResult]:
    return [
        PersonaResult(
            persona=key,
            name=PERSONAS[key]["name"],
            emoji=PERSONAS[key]["emoji"],
            response=raw[key],
        )
        for key in PERSONA_ORDER
    ]


# --- Routes ---

@app.get("/health")
def health():
    return {"status": "ok", "model": MODEL}


@app.get("/personas")
def list_personas():
    return [
        {
            "key": key,
            "name": p["name"],
            "emoji": p["emoji"],
            "color": p["color"],
        }
        for key, p in PERSONAS.items()
    ]


@app.post("/review", response_model=ReviewResponse)
def review(req: ReviewRequest):
    """
    Run all 5 personas sequentially and return the complete review.
    Blocking — waits for all personas to finish (~30-60s depending on complexity).
    """
    try:
        raw = run_team(req.feature_request)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    return ReviewResponse(
        feature_request=req.feature_request,
        results=_build_results(req.feature_request, raw),
    )


@app.post("/review/stream")
def review_stream(req: ReviewRequest):
    """
    Stream the review as Server-Sent Events.

    Each SSE event has the shape:
      data: {"persona": "architect", "name": "Architect", "emoji": "🏗️", "delta": "...text..."}

    A final event signals completion:
      data: {"done": true}

    Connect with:
      curl -N -X POST http://localhost:8000/review/stream \\
        -H "Content-Type: application/json" \\
        -d '{"feature_request": "build a rate limiter"}'
    """

    def event_generator() -> Generator[str, None, None]:
        token_queue: queue.Queue = queue.Queue()
        SENTINEL = object()

        def callback(persona_key: str, delta: str):
            token_queue.put((persona_key, delta))

        def worker():
            try:
                run_team(req.feature_request, stream_callback=callback)
            finally:
                token_queue.put(SENTINEL)

        thread = threading.Thread(target=worker, daemon=True)
        thread.start()

        while True:
            item = token_queue.get()
            if item is SENTINEL:
                yield f"data: {json.dumps({'done': True})}\n\n"
                break
            persona_key, delta = item
            payload = {
                "persona": persona_key,
                "name": PERSONAS[persona_key]["name"],
                "emoji": PERSONAS[persona_key]["emoji"],
                "delta": delta,
            }
            yield f"data: {json.dumps(payload)}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",  # disable nginx buffering if proxied
        },
    )
