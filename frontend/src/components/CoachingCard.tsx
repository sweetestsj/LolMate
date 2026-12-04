import { CoachingMoment, MomentType } from "../api/types";
import { TranslationDict } from "../i18n/translations";

interface CoachingCardProps {
  moment: CoachingMoment;
  activeRecallEnabled: boolean;
  revealed: boolean;
  t: TranslationDict;
  onToggleActiveRecall: () => void;
  onToggleReveal: () => void;
}

const BADGE_CLASSES: Record<MomentType, string> = {
  hard_blunder: "border-rose-500/40 bg-rose-500/15 text-rose-300",
  soft_blunder: "border-amber-500/40 bg-amber-500/15 text-amber-300",
  best_play: "border-emerald-500/40 bg-emerald-500/15 text-emerald-300",
};

export function CoachingCard({
  moment,
  activeRecallEnabled,
  revealed,
  t,
  onToggleActiveRecall,
  onToggleReveal,
}: CoachingCardProps) {
  const typeLabel =
    moment.moment_type === "hard_blunder"
      ? t.hardBlunder
      : moment.moment_type === "soft_blunder"
        ? t.softBlunder
        : t.bestPlay;

  const showTip = !activeRecallEnabled || revealed;

  return (
    <section className="rounded-2xl border border-slate-800 bg-slate-900 p-5 shadow-lg">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex flex-wrap items-center gap-2">
          <span
            className={`inline-flex items-center gap-1.5 rounded-lg border px-2.5 py-1 text-xs font-bold ${
              BADGE_CLASSES[moment.moment_type]
            }`}
          >
            <span>{moment.symbol}</span>
            <span>{typeLabel}</span>
          </span>
          <h3 className="text-base font-bold text-white">{moment.title}</h3>
          <span className="rounded-full border border-slate-700 bg-slate-950 px-2.5 py-0.5 text-[11px] text-slate-300">
            {moment.source === "gemini" ? t.sourceGemini : t.sourceDeterministic}
          </span>
        </div>

        <label className="inline-flex cursor-pointer items-center gap-2 text-xs text-slate-300">
          <input
            type="checkbox"
            checked={activeRecallEnabled}
            onChange={onToggleActiveRecall}
            className="h-4 w-4 rounded border-slate-600 bg-slate-800 accent-sky-500"
          />
          <span>{t.activeRecallLabel}</span>
        </label>
      </div>

      {showTip ? (
        <div className="mt-4 flex flex-wrap items-center justify-between gap-3 rounded-xl border border-slate-700/80 bg-slate-950/80 p-4">
          <p className="text-base font-medium leading-relaxed text-slate-100">
            {moment.coaching_tip}
          </p>
          {activeRecallEnabled ? (
            <button
              type="button"
              onClick={onToggleReveal}
              className="rounded-lg border border-slate-700 bg-slate-800 px-3 py-1.5 text-xs font-medium text-slate-300 hover:bg-slate-700"
            >
              {t.hideButton}
            </button>
          ) : null}
        </div>
      ) : (
        <div className="mt-4 flex flex-col gap-3 rounded-xl border border-sky-500/40 bg-sky-500/10 p-4 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <div className="text-xs font-semibold uppercase tracking-wider text-sky-300">
              {t.activeRecallHeading}
            </div>
            <p className="mt-1 text-sm text-slate-100">{moment.active_recall_prompt}</p>
          </div>
          <button
            type="button"
            onClick={onToggleReveal}
            className="shrink-0 rounded-lg bg-sky-500 px-4 py-2 text-xs font-bold text-slate-950 transition hover:bg-sky-400"
          >
            {t.revealButton}
          </button>
        </div>
      )}
    </section>
  );
}
