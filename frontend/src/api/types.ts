export type Language = "en" | "ko";
export type MinimapSide = "right" | "left";
export type MomentType = "hard_blunder" | "soft_blunder" | "best_play";
export type MomentSymbol = "??" | "?" | "✓";
export type CoachingSource = "deterministic" | "gemini";

export interface MomentStatsSnapshot {
  gold_total: number;
  unspent_gold: number;
  gold_diff: number;
  cs: number;
  level: number;
  x: number;
  y: number;
  objective: string | null;
  bounty: number | null;
}

export interface CoachingMoment {
  id: string;
  timestamp_ms: number;
  timestamp_label: string;
  moment_type: MomentType;
  symbol: MomentSymbol;
  rule_id: string;
  severity_score: number;
  title: string;
  coaching_tip: string;
  active_recall_prompt: string;
  stats_snapshot: MomentStatsSnapshot;
  source: CoachingSource;
  frame_url: string | null;
  minimap_url: string | null;
}

export interface PerceivedRank {
  tier: string;
  division: string;
  score: number;
  label: string;
}

export interface MatchReview {
  match_id: string;
  champion: string;
  role: string;
  win: boolean;
  duration_sec: number;
  kda: string;
  cs_per_min: number;
  vision_score: number;
  lang: Language;
  perceived_rank: PerceivedRank;
  main_habit_takeaway: string;
  moments: CoachingMoment[];
  is_remake: boolean;
  is_unsupported_queue: boolean;
  ai_used: boolean;
}
