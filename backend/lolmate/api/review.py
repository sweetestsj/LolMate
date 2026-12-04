"""Post-game review & demo frame API routes."""

from typing import Annotated

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import Response
from pydantic import BaseModel

from lolmate.capture import crop_minimap, render_synthetic_frame
from lolmate.config import Language, MinimapSide, settings
from lolmate.engine import MatchReview, analyze_match
from lolmate.fixtures import DEMO_PUUID, load_fixture_pair
from lolmate.riot.models import MatchData, TimelineData

router = APIRouter(prefix="/api", tags=["review"])


class AnalyzeMatchRequest(BaseModel):
    match: MatchData
    timeline: TimelineData
    puuid: str
    lang: Language = "en"


def _attach_demo_frame_urls(review: MatchReview, minimap_side: MinimapSide) -> MatchReview:
    updated = [
        m.model_copy(
            update={
                "frame_url": f"/api/demo/frames/{m.id}.jpg?minimap_side={minimap_side}",
                "minimap_url": f"/api/demo/minimap/{m.id}.jpg?minimap_side={minimap_side}",
            }
        )
        for m in review.moments
    ]
    return review.model_copy(update={"moments": updated})


def _find_demo_moment(moment_id: str, lang: Language = "en"):
    match, timeline = load_fixture_pair("sample")
    review = analyze_match(match=match, timeline=timeline, puuid=DEMO_PUUID, lang=lang)
    for moment in review.moments:
        if moment.id == moment_id:
            return moment
    return None


@router.get("/demo/review", response_model=MatchReview)
def get_demo_review(
    lang: Annotated[Language, Query()] = settings.default_lang,
    minimap_side: Annotated[MinimapSide, Query()] = settings.minimap_side,
) -> MatchReview:
    """Return a deterministic review for the bundled offline demo match with frame URLs."""
    match, timeline = load_fixture_pair("sample")
    review = analyze_match(match=match, timeline=timeline, puuid=DEMO_PUUID, lang=lang)
    return _attach_demo_frame_urls(review, minimap_side=minimap_side)


@router.get("/demo/frames/{moment_id}.jpg")
def get_demo_frame(
    moment_id: str,
    minimap_side: Annotated[MinimapSide, Query()] = settings.minimap_side,
) -> Response:
    """Serve a synthetic 720p full-screen JPEG for a demo moment."""
    moment = _find_demo_moment(moment_id)
    if moment is None:
        raise HTTPException(status_code=404, detail=f"Demo moment '{moment_id}' not found.")
    frame_bytes = render_synthetic_frame(
        title=moment.title,
        timestamp_label=moment.timestamp_label,
        x=moment.stats_snapshot.x,
        y=moment.stats_snapshot.y,
        symbol=moment.symbol,
        minimap_side=minimap_side,
    )
    return Response(content=frame_bytes, media_type="image/jpeg")


@router.get("/demo/minimap/{moment_id}.jpg")
def get_demo_minimap(
    moment_id: str,
    minimap_side: Annotated[MinimapSide, Query()] = settings.minimap_side,
) -> Response:
    """Serve a cropped and zoomed minimap inset JPEG for a demo moment."""
    moment = _find_demo_moment(moment_id)
    if moment is None:
        raise HTTPException(status_code=404, detail=f"Demo moment '{moment_id}' not found.")
    frame_bytes = render_synthetic_frame(
        title=moment.title,
        timestamp_label=moment.timestamp_label,
        x=moment.stats_snapshot.x,
        y=moment.stats_snapshot.y,
        symbol=moment.symbol,
        minimap_side=minimap_side,
    )
    minimap_bytes = crop_minimap(frame_bytes, side=minimap_side)
    return Response(content=minimap_bytes, media_type="image/jpeg")


@router.post("/review/analyze", response_model=MatchReview)
def post_analyze_match(payload: AnalyzeMatchRequest) -> MatchReview:
    """Analyze a supplied Riot Match-v5 + Timeline payload deterministically."""
    try:
        return analyze_match(
            match=payload.match,
            timeline=payload.timeline,
            puuid=payload.puuid,
            lang=payload.lang,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
