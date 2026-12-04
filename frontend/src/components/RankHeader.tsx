import { Language, MatchReview } from "../api/types";
import { TranslationDict } from "../i18n/translations";

interface RankHeaderProps {
  review: MatchReview;
  lang: Language;
  t: TranslationDict;
  onChangeLang: (lang: Language) => void;
  onOpenSettings: () => void;
}

export function RankHeader({
  review,
  lang,
  t,
  onChangeLang,
  onOpenSettings,
}: RankHeaderProps) {
  const mins = Math.floor(review.duration_sec / 60);
  const secs = String(review.duration_sec % 60).padStart(2, "0");

  return (
    <header className="rounded-2xl border border-slate-800 bg-slate-900/90 p-5 shadow-lg">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex flex-wrap items-center gap-2">
          <span className="text-lg font-bold tracking-tight text-white">{t.title}</span>
          <span className="rounded-full border border-emerald-500/40 bg-emerald-500/10 px-2.5 py-0.5 text-xs font-medium text-emerald-300">
            {t.riotSafeBadge}
          </span>
          <span className="rounded-full border border-sky-500/40 bg-sky-500/10 px-2.5 py-0.5 text-xs font-medium text-sky-300">
            {t.demoModeBadge} • {review.match_id}
          </span>
        </div>

        <div className="flex items-center gap-2">
          <div
            className="inline-flex rounded-lg border border-slate-700 bg-slate-950 p-0.5"
            role="group"
            aria-label="Language selector"
          >
            <button
              type="button"
              onClick={() => onChangeLang("en")}
              className={`rounded-md px-2.5 py-1 text-xs font-semibold transition ${
                lang === "en" ? "bg-sky-500 text-slate-950" : "text-slate-300 hover:text-white"
              }`}
            >
              EN
            </button>
            <button
              type="button"
              onClick={() => onChangeLang("ko")}
              className={`rounded-md px-2.5 py-1 text-xs font-semibold transition ${
                lang === "ko" ? "bg-sky-500 text-slate-950" : "text-slate-300 hover:text-white"
              }`}
            >
              한국어
            </button>
          </div>

          <button
            type="button"
            onClick={onOpenSettings}
            className="rounded-lg border border-slate-700 bg-slate-800 px-3 py-1.5 text-xs font-medium text-slate-200 transition hover:bg-slate-700"
          >
            {t.settingsButton}
          </button>
        </div>
      </div>

      <div className="mt-4 grid grid-cols-1 gap-4 md:grid-cols-[auto_1fr] md:items-center">
        <div className="flex items-center gap-4 rounded-xl border border-indigo-500/40 bg-indigo-500/10 px-4 py-3">
          <div>
            <div className="text-[11px] font-semibold uppercase tracking-wider text-indigo-300">
              {t.perceivedRank}
            </div>
            <div className="mt-0.5 text-2xl font-extrabold text-white">
              {review.perceived_rank.label}
            </div>
          </div>
          <div className="border-l border-indigo-500/30 pl-4 text-center">
            <div className="text-[11px] text-indigo-200">{t.scoreLabel}</div>
            <div className="text-xl font-bold text-indigo-300">{review.perceived_rank.score}</div>
          </div>
        </div>

        <div className="flex flex-col gap-2">
          <div className="flex flex-wrap items-center gap-2 text-xs text-slate-300">
            <span
              className={`rounded px-2 py-0.5 font-semibold ${
                review.win
                  ? "bg-emerald-500/20 text-emerald-300"
                  : "bg-rose-500/20 text-rose-300"
              }`}
            >
              {review.win ? t.win : t.loss}
            </span>
            <span className="font-semibold text-white">
              {review.champion} ({review.role})
            </span>
            <span>• {review.kda}</span>
            <span>
              • {review.cs_per_min} {t.csPerMin}
            </span>
            <span>
              • {t.vision} {review.vision_score}
            </span>
            <span>
              • {mins}:{secs}
            </span>
          </div>

          <p className="rounded-lg border border-slate-700/80 bg-slate-950/70 px-3.5 py-2 text-sm font-medium text-amber-200">
            {review.main_habit_takeaway}
          </p>
        </div>
      </div>
    </header>
  );
}
