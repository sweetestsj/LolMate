"""Typed Pydantic models for Riot official Match-v5 and Match-v5 Timeline payloads."""

from pydantic import BaseModel, ConfigDict, Field, field_validator


class _RiotModel(BaseModel):
    """Base model ignoring extra Riot API fields for forward compatibility."""

    model_config = ConfigDict(extra="ignore")


class Position(_RiotModel):
    x: int = 0
    y: int = 0


class ParticipantStats(_RiotModel):
    puuid: str
    participantId: int
    teamId: int = 100
    championName: str = "Unknown"
    teamPosition: str = ""
    individualPosition: str = ""

    @field_validator("championName", mode="before")
    @classmethod
    def _coerce_champion(cls, value: object) -> str:
        return str(value) if value else "Unknown"

    @field_validator("teamPosition", "individualPosition", mode="before")
    @classmethod
    def _coerce_position(cls, value: object) -> str:
        return str(value) if value else ""
    kills: int = 0
    deaths: int = 0
    assists: int = 0
    totalMinionsKilled: int = 0
    neutralMinionsKilled: int = 0
    goldEarned: int = 0
    visionScore: int = 0
    totalDamageDealtToChampions: int = 0
    win: bool = False

    @property
    def total_cs(self) -> int:
        return self.totalMinionsKilled + self.neutralMinionsKilled

    @property
    def role_label(self) -> str:
        raw = (self.teamPosition or self.individualPosition or "UNKNOWN").upper()
        mapping = {
            "TOP": "TOP",
            "JUNGLE": "JUNGLE",
            "MIDDLE": "MID",
            "MID": "MID",
            "BOTTOM": "ADC",
            "UTILITY": "SUPPORT",
        }
        return mapping.get(raw, "FLEX")


class MatchMetadata(_RiotModel):
    matchId: str
    participants: list[str] = Field(default_factory=list)


class MatchInfo(_RiotModel):
    gameDuration: int = 0
    gameCreation: int = 0
    gameEndTimestamp: int | None = None
    queueId: int = 420
    participants: list[ParticipantStats] = Field(default_factory=list)


class MatchData(_RiotModel):
    metadata: MatchMetadata
    info: MatchInfo

    def find_participant(self, puuid: str) -> ParticipantStats | None:
        for p in self.info.participants:
            if p.puuid == puuid:
                return p
        return None


class ParticipantFrame(_RiotModel):
    participantId: int
    totalGold: int = 0
    currentGold: int = 0
    level: int = 1
    minionsKilled: int = 0
    jungleMinionsKilled: int = 0
    position: Position | None = None

    @property
    def total_cs(self) -> int:
        return self.minionsKilled + self.jungleMinionsKilled


class TimelineEvent(_RiotModel):
    type: str
    timestamp: int = 0
    participantId: int | None = None
    killerId: int | None = None
    victimId: int | None = None
    creatorId: int | None = None
    assistingParticipantIds: list[int] = Field(default_factory=list)
    position: Position | None = None
    monsterType: str | None = None
    monsterSubType: str | None = None
    buildingType: str | None = None
    laneType: str | None = None
    wardType: str | None = None
    bounty: int | None = None


class TimelineFrame(_RiotModel):
    timestamp: int = 0
    participantFrames: dict[str, ParticipantFrame] = Field(default_factory=dict)
    events: list[TimelineEvent] = Field(default_factory=list)


class TimelineInfo(_RiotModel):
    frameInterval: int = 60000
    frames: list[TimelineFrame] = Field(default_factory=list)


class TimelineData(_RiotModel):
    metadata: MatchMetadata
    info: TimelineInfo
