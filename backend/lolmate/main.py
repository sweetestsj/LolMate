"""FastAPI entrypoint for the LoLMate local companion."""

from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from lolmate import __version__
from lolmate.api.review import router as review_router
from lolmate.config import Language, settings
from lolmate.i18n import get_text

FRONTEND_DIST_DIR = Path(__file__).resolve().parents[2] / "frontend" / "dist"


def _resolve_frontend_dist_dir() -> Path | None:
    """Locate built frontend/dist in explicit config, repo root, or container /app."""
    candidates: list[Path] = []
    if settings.frontend_dist_dir:
        candidates.append(Path(settings.frontend_dist_dir))
    candidates.extend(
        [
            FRONTEND_DIST_DIR,
            Path.cwd() / "frontend" / "dist",
            Path("/app/frontend/dist"),
        ]
    )
    for path in candidates:
        if path.is_dir():
            return path
    return None


class HealthResponse(BaseModel):
    status: str
    version: str
    lang: Language
    message: str
    riot_policy_mode: str
    ai_model: str


def create_app() -> FastAPI:
    app = FastAPI(
        title="LoLMate",
        version=__version__,
        description="Riot-policy-safe Post-Game / Replay Point Coaching companion.",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://127.0.0.1:5173", "http://localhost:5173"],
        allow_methods=["GET", "POST", "PUT", "DELETE"],
        allow_headers=["*"],
    )

    app.include_router(review_router)

    @app.get("/api/health", response_model=HealthResponse)
    def health(lang: Annotated[Language, Query()] = settings.default_lang) -> HealthResponse:
        return HealthResponse(
            status="ok",
            version=__version__,
            lang=lang,
            message=get_text("status_ready", lang),
            riot_policy_mode="post_game_only",
            ai_model=settings.gemini_model,
        )

    dist_dir = _resolve_frontend_dist_dir()
    if dist_dir is not None:
        app.mount("/", StaticFiles(directory=dist_dir, html=True), name="frontend")

    return app


app = create_app()
