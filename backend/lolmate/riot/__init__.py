"""Official Riot Match-v5 & Timeline API client and typed schemas (post-game only)."""

from lolmate.riot.client import RiotAPIError, RiotMatchClient, normalize_region
from lolmate.riot.live_lifecycle import GameLifecycleDetector, GameLifecycleEvent
from lolmate.riot.models import (
    MatchData,
    MatchInfo,
    MatchMetadata,
    ParticipantFrame,
    ParticipantStats,
    Position,
    TimelineData,
    TimelineEvent,
    TimelineFrame,
    TimelineInfo,
)

__all__ = [
    "GameLifecycleDetector",
    "GameLifecycleEvent",
    "MatchData",
    "MatchInfo",
    "MatchMetadata",
    "ParticipantFrame",
    "ParticipantStats",
    "Position",
    "RiotAPIError",
    "RiotMatchClient",
    "TimelineData",
    "TimelineEvent",
    "TimelineFrame",
    "TimelineInfo",
    "normalize_region",
]
