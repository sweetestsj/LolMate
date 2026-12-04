"""Bundled offline Riot Match-v5 + Timeline fixtures for demo mode and deterministic tests."""

import json
from pathlib import Path

from lolmate.riot.models import MatchData, TimelineData

FIXTURES_DIR = Path(__file__).parent
DEMO_PUUID = "demo-puuid-ahri-mid-001"


def load_fixture_pair(prefix: str = "sample") -> tuple[MatchData, TimelineData]:
    match_path = FIXTURES_DIR / f"{prefix}_match.json"
    timeline_path = FIXTURES_DIR / f"{prefix}_timeline.json"
    match = MatchData.model_validate(json.loads(match_path.read_text(encoding="utf-8")))
    timeline = TimelineData.model_validate(json.loads(timeline_path.read_text(encoding="utf-8")))
    return match, timeline
