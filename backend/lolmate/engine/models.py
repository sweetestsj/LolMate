"""Typed output models for the deterministic macro rule engine and review API."""

from typing import Literal

from pydantic import BaseModel, Field

from lolmate.config import Language

MomentType = Literal["hard_blunder", "soft_blunder", "best_play"]
MomentSymbol = Literal["??", "?", "✓"]
CoachingSource = Literal["deterministic", "gemini"]


class MomentStatsSnapshot(BaseModel):
    gold_total: int = 0
    unspent_gold: int = 0
    gold_diff: int = 0
    cs: int = 0
    level: int = 1
    x: int = 0
    y: int = 0
    objective: str | None = None
    bounty: int | None = None


class CoachingMoment(BaseModel):
    id: str
    timestamp_ms: int
    timestamp_label: str
    moment_type: MomentType
    symbol: MomentSymbol
    rule_id: str
    severity_score: float
    title: str
    coaching_tip: str
    active_recall_prompt: str
    stats_snapshot: MomentStatsSnapshot = Field(default_factory=MomentStatsSnapshot)
    source: CoachingSource = "deterministic"
    frame_url: str | None = None
    minimap_url: str | None = None


class PerceivedRank(BaseModel):
    tier: str
    division: str
    score: int
    label: str


class MatchReview(BaseModel):
    match_id: str
    champion: str
    role: str
    win: bool
    duration_sec: int
    kda: str
    cs_per_min: float
    vision_score: int
    lang: Language
    perceived_rank: PerceivedRank
    main_habit_takeaway: str
    moments: list[CoachingMoment]
    is_remake: bool = False
    is_unsupported_queue: bool = False
    ai_used: bool = False
