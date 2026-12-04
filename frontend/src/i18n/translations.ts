export type Language = "en" | "ko";

export interface TranslationDict {
  title: string;
  subtitle: string;
  riotSafeBadge: string;
  hardBlunder: string;
  softBlunder: string;
  bestPlay: string;
  milestoneNotice: string;
}

export const TRANSLATIONS: Record<Language, TranslationDict> = {
  en: {
    title: "LoLMate",
    subtitle: "2-minute post-game League of Legends point coaching.",
    riotSafeBadge: "100% Post-Game • Zero Live Alerts",
    hardBlunder: "Hard Blunder",
    softBlunder: "Soft Blunder",
    bestPlay: "Best Play",
    milestoneNotice: "M0 Foundation ready — macro engine & timeline review arrive in M1–M3.",
  },
  ko: {
    title: "LoLMate",
    subtitle: "큐 사이 2분 만에 끝내는 리그 오브 레전드 게임 후 포인트 코칭.",
    riotSafeBadge: "100% 게임 후 복기 • 실시간 알림 없음",
    hardBlunder: "치명적 실수",
    softBlunder: "아쉬운 판단",
    bestPlay: "베스트 플레이",
    milestoneNotice: "M0 기반 구축 완료 — 매크로 엔진과 타임라인 복기는 M1–M3에서 제공됩니다.",
  },
};
