"""Post-game review API routes (demo fixture + direct Match-v5/Timeline analysis)."""

from typing import Annotated

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from lolmate.config import Language, settings
from lolmate.engine import MatchReview, analyze_match
from lolmate.fixtures import DEMO_PUUID, load_fixture_pair
from lolmate.riot.models import MatchData, TimelineData

router = APIRouter(prefix="/api", tags=["review"])


class AnalyzeMatchRequest(BaseModel):
    match: MatchData
    timeline: TimelineData
    puuid: str
    lang: Language = "en"


@router.get("/demo/review", response_model=MatchReview)
def get_demo_review(
    lang: Annotated[Language, Query()] = settings.default_lang,
) -> MatchReview:
    """Return a deterministic review for the bundled offline demo match."""
    match, timeline = load_fixture_pair("sample")
    return analyze_match(match=match, timeline=timeline, puuid=DEMO_PUUID, lang=lang)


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
