import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import App from "./App";
import { MatchReview } from "./api/types";
import { TRANSLATIONS } from "./i18n/translations";

const MOCK_REVIEW_EN: MatchReview = {
  match_id: "KR_7419001234",
  champion: "Ahri",
  role: "MID",
  win: true,
  duration_sec: 1740,
  kda: "8/4/9",
  cs_per_min: 7.3,
  vision_score: 28,
  lang: "en",
  perceived_rank: { tier: "Emerald", division: "IV", score: 69, label: "Emerald IV" },
  main_habit_takeaway: "Main habit: Reset 45s before Dragon/Baron and enter river with teammates.",
  is_remake: false,
  is_unsupported_queue: false,
  ai_used: false,
  moments: [
    {
      id: "m1_clutch_skirmish_win",
      timestamp_ms: 342000,
      timestamp_label: "05:42",
      moment_type: "best_play",
      symbol: "✓",
      rule_id: "clutch_skirmish_win",
      severity_score: 79,
      title: "High-Value Skirmish Win",
      coaching_tip: "Won a clean solo kill without dying; push nearby waves immediately.",
      active_recall_prompt: "You just won the skirmish cleanly. What is the immediate follow-up?",
      stats_snapshot: {
        gold_total: 2380,
        unspent_gold: 410,
        gold_diff: 260,
        cs: 48,
        level: 6,
        x: 7550,
        y: 7620,
        objective: null,
        bounty: 300,
      },
      source: "deterministic",
      frame_url: "/api/demo/frames/m1_clutch_skirmish_win.jpg?minimap_side=right",
      minimap_url: "/api/demo/minimap/m1_clutch_skirmish_win.jpg?minimap_side=right",
    },
    {
      id: "m2_pre_objective_death",
      timestamp_ms: 815000,
      timestamp_label: "13:35",
      moment_type: "hard_blunder",
      symbol: "??",
      rule_id: "pre_objective_death",
      severity_score: 91,
      title: "Pre-Dragon Death",
      coaching_tip: "Died 26s before enemy Dragon; reset 45s earlier with teammates.",
      active_recall_prompt: "Enemy Dragon spawns in 26s. What is your best setup play?",
      stats_snapshot: {
        gold_total: 5620,
        unspent_gold: 940,
        gold_diff: 210,
        cs: 110,
        level: 11,
        x: 9680,
        y: 4620,
        objective: "DRAGON",
        bounty: 300,
      },
      source: "deterministic",
      frame_url: "/api/demo/frames/m2_pre_objective_death.jpg?minimap_side=right",
      minimap_url: "/api/demo/minimap/m2_pre_objective_death.jpg?minimap_side=right",
    },
  ],
};

const MOCK_REVIEW_KO: MatchReview = {
  ...MOCK_REVIEW_EN,
  lang: "ko",
  perceived_rank: { tier: "Emerald", division: "IV", score: 69, label: "에메랄드 IV" },
  main_habit_takeaway: "핵심 습관: 용·바론 45초 전 귀환하고 팀원과 함께 강가 시야를 잡으세요.",
  moments: MOCK_REVIEW_EN.moments.map((m, idx) =>
    idx === 0
      ? {
          ...m,
          title: "핵심 교전 승리",
          coaching_tip: "노데스로 솔로킬 승리. 킬 직후 주변 웨이브와 포탑 채굴로 이득을 굴리세요.",
          active_recall_prompt: "교전에서 깔끔하게 승리했습니다. 직후 챙길 이득은 무엇일까요?",
        }
      : {
          ...m,
          title: "드래곤 직전 데스",
          coaching_tip: "상대 드래곤 26초 전 데스. 45초 전 귀환 후 팀원과 강가 시야를 잡으세요.",
          active_recall_prompt: "드래곤 26초 전 상황입니다. 최선의 사전 운영은 무엇일까요?",
        }
  ),
};

describe("LoLMate M3 Review UI", () => {
  beforeEach(() => {
    window.localStorage.clear();
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: RequestInfo | URL) => {
        const url = String(input);
        const body = url.includes("lang=ko") ? MOCK_REVIEW_KO : MOCK_REVIEW_EN;
        return new Response(JSON.stringify(body), {
          status: 200,
          headers: { "Content-Type": "application/json" },
        });
      })
    );
  });

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("renders perceived rank, main habit, clickable timeline, and switches EN <-> 한국어", async () => {
    render(<App />);

    expect(await screen.findByText("Emerald IV")).toBeInTheDocument();
    expect(screen.getByText(MOCK_REVIEW_EN.main_habit_takeaway)).toBeInTheDocument();
    expect(screen.getByText(MOCK_REVIEW_EN.moments[0].coaching_tip)).toBeInTheDocument();

    // Click second moment (?? Hard Blunder) on timeline
    fireEvent.click(screen.getByRole("button", { name: /13:35/ }));
    expect(screen.getByText(MOCK_REVIEW_EN.moments[1].coaching_tip)).toBeInTheDocument();

    // Switch to Korean
    fireEvent.click(screen.getByRole("button", { name: "한국어" }));
    expect(await screen.findByText("에메랄드 IV")).toBeInTheDocument();
    expect(window.localStorage.getItem("lolmate_lang")).toBe("ko");
    expect(screen.getByText(MOCK_REVIEW_KO.moments[1].coaching_tip)).toBeInTheDocument();
  });

  it("supports Active-Recall hide and reveal flow", async () => {
    render(<App />);
    await screen.findByText("Emerald IV");

    const toggle = screen.getByRole("checkbox", { name: TRANSLATIONS.en.activeRecallLabel });
    fireEvent.click(toggle);

    // Tip hidden, active-recall prompt shown
    expect(screen.queryByText(MOCK_REVIEW_EN.moments[0].coaching_tip)).not.toBeInTheDocument();
    expect(screen.getByText(MOCK_REVIEW_EN.moments[0].active_recall_prompt)).toBeInTheDocument();

    // Reveal tip
    fireEvent.click(screen.getByRole("button", { name: TRANSLATIONS.en.revealButton }));
    expect(screen.getByText(MOCK_REVIEW_EN.moments[0].coaching_tip)).toBeInTheDocument();
  });

  it("updates minimap side in Settings drawer and persists to localStorage", async () => {
    render(<App />);
    await screen.findByText("Emerald IV");

    fireEvent.click(screen.getByRole("button", { name: TRANSLATIONS.en.settingsButton }));
    fireEvent.click(screen.getByRole("button", { name: TRANSLATIONS.en.minimapLeft }));

    await waitFor(() => {
      expect(window.localStorage.getItem("lolmate_minimap_side")).toBe("left");
    });
  });

  it("maintains identical translation keys across EN and KO", () => {
    expect(Object.keys(TRANSLATIONS.en).sort()).toEqual(Object.keys(TRANSLATIONS.ko).sort());
  });
});
