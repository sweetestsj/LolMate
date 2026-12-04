import { useCallback, useEffect, useState } from "react";
import { fetchDemoReview } from "./api/client";
import { Language, MatchReview, MinimapSide } from "./api/types";
import { CoachingCard } from "./components/CoachingCard";
import { FrameWithMinimap } from "./components/FrameWithMinimap";
import { MomentTimeline } from "./components/MomentTimeline";
import { RankHeader } from "./components/RankHeader";
import { SettingsDrawer } from "./components/SettingsDrawer";
import { TRANSLATIONS } from "./i18n/translations";

function readStoredLang(): Language {
  try {
    const saved = window.localStorage.getItem("lolmate_lang");
    return saved === "ko" ? "ko" : "en";
  } catch {
    return "en";
  }
}

function readStoredMinimapSide(): MinimapSide {
  try {
    const saved = window.localStorage.getItem("lolmate_minimap_side");
    return saved === "left" ? "left" : "right";
  } catch {
    return "right";
  }
}

export function App() {
  const [lang, setLang] = useState<Language>(readStoredLang);
  const [minimapSide, setMinimapSide] = useState<MinimapSide>(readStoredMinimapSide);
  const [activeRecallEnabled, setActiveRecallEnabled] = useState<boolean>(false);
  const [revealedIds, setRevealedIds] = useState<Record<string, boolean>>({});
  const [aiEnabled, setAiEnabled] = useState<boolean>(true);
  const [settingsOpen, setSettingsOpen] = useState<boolean>(false);

  const [review, setReview] = useState<MatchReview | null>(null);
  const [selectedIndex, setSelectedIndex] = useState<number>(0);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  const t = TRANSLATIONS[lang];

  const loadReview = useCallback(async (targetLang: Language, side: MinimapSide) => {
    setLoading(true);
    setError(null);
    try {
      const data = await fetchDemoReview(targetLang, side);
      setReview(data);
      setSelectedIndex((prev) =>
        data.moments.length > 0 ? Math.min(prev, data.moments.length - 1) : 0
      );
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadReview(lang, minimapSide);
  }, [lang, minimapSide, loadReview]);

  const handleChangeLang = (nextLang: Language) => {
    setLang(nextLang);
    try {
      window.localStorage.setItem("lolmate_lang", nextLang);
    } catch {
      // Ignore storage errors in restricted environments
    }
  };

  const handleChangeMinimapSide = (nextSide: MinimapSide) => {
    setMinimapSide(nextSide);
    try {
      window.localStorage.setItem("lolmate_minimap_side", nextSide);
    } catch {
      // Ignore storage errors
    }
  };

  const currentMoment =
    review && review.moments.length > 0 ? review.moments[selectedIndex] ?? review.moments[0] : null;

  const handleToggleReveal = () => {
    if (!currentMoment) return;
    setRevealedIds((prev) => ({ ...prev, [currentMoment.id]: !prev[currentMoment.id] }));
  };

  return (
    <main className="mx-auto flex min-h-screen max-w-6xl flex-col gap-4 px-4 py-6 sm:px-6">
      {review ? (
        <RankHeader
          review={review}
          lang={lang}
          t={t}
          onChangeLang={handleChangeLang}
          onOpenSettings={() => setSettingsOpen(true)}
        />
      ) : (
        <header className="flex items-center justify-between rounded-2xl border border-slate-800 bg-slate-900 p-5">
          <div>
            <h1 className="text-xl font-bold text-white">{t.title}</h1>
            <p className="text-xs text-slate-400">{t.subtitle}</p>
          </div>
          <div className="inline-flex rounded-lg border border-slate-700 bg-slate-950 p-0.5">
            <button
              type="button"
              onClick={() => handleChangeLang("en")}
              className={`rounded-md px-2.5 py-1 text-xs font-semibold ${
                lang === "en" ? "bg-sky-500 text-slate-950" : "text-slate-300"
              }`}
            >
              EN
            </button>
            <button
              type="button"
              onClick={() => handleChangeLang("ko")}
              className={`rounded-md px-2.5 py-1 text-xs font-semibold ${
                lang === "ko" ? "bg-sky-500 text-slate-950" : "text-slate-300"
              }`}
            >
              한국어
            </button>
          </div>
        </header>
      )}

      {loading ? (
        <div className="rounded-2xl border border-slate-800 bg-slate-900 p-10 text-center text-sm text-slate-300">
          {t.loading}
        </div>
      ) : error ? (
        <div className="flex items-center justify-between rounded-2xl border border-rose-500/40 bg-rose-500/10 p-5 text-sm text-rose-200">
          <span>
            {t.errorPrefix} {error}
          </span>
          <button
            type="button"
            onClick={() => void loadReview(lang, minimapSide)}
            className="rounded-lg bg-rose-500 px-3 py-1.5 text-xs font-semibold text-white hover:bg-rose-400"
          >
            {t.retry}
          </button>
        </div>
      ) : review && currentMoment ? (
        <>
          <MomentTimeline
            moments={review.moments}
            selectedIndex={selectedIndex}
            t={t}
            onSelect={setSelectedIndex}
          />
          <CoachingCard
            moment={currentMoment}
            activeRecallEnabled={activeRecallEnabled}
            revealed={Boolean(revealedIds[currentMoment.id])}
            t={t}
            onToggleActiveRecall={() => setActiveRecallEnabled((v) => !v)}
            onToggleReveal={handleToggleReveal}
          />
          <FrameWithMinimap moment={currentMoment} t={t} />
        </>
      ) : (
        <div className="rounded-2xl border border-slate-800 bg-slate-900 p-8 text-center text-sm text-slate-400">
          {t.noMoments}
        </div>
      )}

      <SettingsDrawer
        open={settingsOpen}
        minimapSide={minimapSide}
        aiEnabled={aiEnabled}
        t={t}
        onChangeMinimapSide={handleChangeMinimapSide}
        onToggleAi={() => setAiEnabled((v) => !v)}
        onClose={() => setSettingsOpen(false)}
      />
    </main>
  );
}

export default App;
