import { Language } from "../api/types";

export interface TranslationDict {
  title: string;
  subtitle: string;
  riotSafeBadge: string;
  demoModeBadge: string;
  hardBlunder: string;
  softBlunder: string;
  bestPlay: string;
  perceivedRank: string;
  scoreLabel: string;
  win: string;
  loss: string;
  csPerMin: string;
  vision: string;
  timelineHeading: string;
  prevMoment: string;
  nextMoment: string;
  frameHeading: string;
  minimapHeading: string;
  goldDiff: string;
  unspentGold: string;
  cs: string;
  level: string;
  activeRecallLabel: string;
  activeRecallHeading: string;
  revealButton: string;
  hideButton: string;
  sourceDeterministic: string;
  sourceGemini: string;
  settingsButton: string;
  settingsTitle: string;
  settingsClose: string;
  minimapSideLabel: string;
  minimapRight: string;
  minimapLeft: string;
  aiToggleLabel: string;
  aiToggleHint: string;
  loading: string;
  errorPrefix: string;
  retry: string;
  noMoments: string;
}

export const TRANSLATIONS: Record<Language, TranslationDict> = {
  en: {
    title: "LoLMate",
    subtitle: "2-minute between-queue point coaching",
    riotSafeBadge: "100% Post-Game • Zero Live Alerts",
    demoModeBadge: "Demo Match",
    hardBlunder: "Hard Blunder",
    softBlunder: "Soft Blunder",
    bestPlay: "Best Play",
    perceivedRank: "Perceived Rank",
    scoreLabel: "Score",
    win: "Victory",
    loss: "Defeat",
    csPerMin: "CS/m",
    vision: "Vision",
    timelineHeading: "Key Moments",
    prevMoment: "Prev",
    nextMoment: "Next",
    frameHeading: "Full-Screen Capture (720p)",
    minimapHeading: "Zoomed Minimap",
    goldDiff: "Gold Diff",
    unspentGold: "Unspent Gold",
    cs: "CS",
    level: "Lv",
    activeRecallLabel: "Active Recall",
    activeRecallHeading: "What's the best play here?",
    revealButton: "Reveal Coaching",
    hideButton: "Hide Tip",
    sourceDeterministic: "Deterministic • 0 ms",
    sourceGemini: "Gemini Flash Lite",
    settingsButton: "Settings",
    settingsTitle: "Companion Settings",
    settingsClose: "Done",
    minimapSideLabel: "Minimap Corner",
    minimapRight: "Bottom-Right (Default)",
    minimapLeft: "Bottom-Left (Flipped)",
    aiToggleLabel: "Optional Gemini Flash Lite",
    aiToggleHint: "Enhances only the 5–8 key moments; falls back offline automatically.",
    loading: "Loading post-game review...",
    errorPrefix: "Could not load review:",
    retry: "Retry",
    noMoments: "No high-leverage macro moments recorded for this match.",
  },
  ko: {
    title: "LoLMate",
    subtitle: "큐 사이 2분 게임 후 포인트 코칭",
    riotSafeBadge: "100% 게임 후 복기 • 실시간 알림 없음",
    demoModeBadge: "데모 매치",
    hardBlunder: "치명적 실수",
    softBlunder: "아쉬운 판단",
    bestPlay: "베스트 플레이",
    perceivedRank: "체감 티어",
    scoreLabel: "점수",
    win: "승리",
    loss: "패배",
    csPerMin: "분당 CS",
    vision: "시야",
    timelineHeading: "핵심 포인트",
    prevMoment: "이전",
    nextMoment: "다음",
    frameHeading: "전체 화면 캡처 (720p)",
    minimapHeading: "확대 미니맵",
    goldDiff: "골드 격차",
    unspentGold: "미사용 골드",
    cs: "CS",
    level: "레벨",
    activeRecallLabel: "능동 회상",
    activeRecallHeading: "이 상황에서 최선의 플레이는?",
    revealButton: "코칭 정답 보기",
    hideButton: "숨기기",
    sourceDeterministic: "결정론 규칙 • 0 ms",
    sourceGemini: "Gemini Flash Lite",
    settingsButton: "설정",
    settingsTitle: "컴패니언 설정",
    settingsClose: "닫기",
    minimapSideLabel: "미니맵 위치",
    minimapRight: "우측 하단 (기본)",
    minimapLeft: "좌측 하단 (반전)",
    aiToggleLabel: "Gemini Flash Lite 코칭 (선택)",
    aiToggleHint: "선별된 5–8개 포인트에만 사용하며, 오프라인 시 규칙 코칭으로 자동 전환됩니다.",
    loading: "게임 후 복기를 불러오는 중...",
    errorPrefix: "복기 데이터를 불러올 수 없습니다:",
    retry: "다시 시도",
    noMoments: "이 경기에서 기록된 핵심 매크로 포인트가 없습니다.",
  },
};
