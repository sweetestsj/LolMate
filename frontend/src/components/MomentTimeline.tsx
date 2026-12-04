import { CoachingMoment, MomentType } from "../api/types";
import { TranslationDict } from "../i18n/translations";

interface MomentTimelineProps {
  moments: CoachingMoment[];
  selectedIndex: number;
  t: TranslationDict;
  onSelect: (index: number) => void;
}

const STYLE_BY_TYPE: Record<
  MomentType,
  { active: string; idle: string; badge: string }
> = {
  hard_blunder: {
    active: "border-rose-400 bg-rose-500/20 text-white ring-2 ring-rose-500/40",
    idle: "border-rose-500/30 bg-rose-500/10 text-rose-100 hover:border-rose-400/70",
    badge: "bg-rose-500 text-white",
  },
  soft_blunder: {
    active: "border-amber-400 bg-amber-500/20 text-white ring-2 ring-amber-500/40",
    idle: "border-amber-500/30 bg-amber-500/10 text-amber-100 hover:border-amber-400/70",
    badge: "bg-amber-400 text-slate-950",
  },
  best_play: {
    active: "border-emerald-400 bg-emerald-500/20 text-white ring-2 ring-emerald-500/40",
    idle: "border-emerald-500/30 bg-emerald-500/10 text-emerald-100 hover:border-emerald-400/70",
    badge: "bg-emerald-400 text-slate-950",
  },
};

export function MomentTimeline({
  moments,
  selectedIndex,
  t,
  onSelect,
}: MomentTimelineProps) {
  return (
    <section className="rounded-2xl border border-slate-800 bg-slate-900/90 p-4">
      <div className="mb-3 flex items-center justify-between gap-2">
        <h2 className="text-xs font-semibold uppercase tracking-wider text-slate-400">
          {t.timelineHeading} ({moments.length})
        </h2>
        <div className="flex items-center gap-2">
          <button
            type="button"
            disabled={selectedIndex <= 0}
            onClick={() => onSelect(Math.max(0, selectedIndex - 1))}
            className="rounded-md border border-slate-700 bg-slate-800 px-2.5 py-1 text-xs font-medium text-slate-200 transition hover:bg-slate-700 disabled:opacity-40"
          >
            ← {t.prevMoment}
          </button>
          <button
            type="button"
            disabled={selectedIndex >= moments.length - 1}
            onClick={() => onSelect(Math.min(moments.length - 1, selectedIndex + 1))}
            className="rounded-md border border-slate-700 bg-slate-800 px-2.5 py-1 text-xs font-medium text-slate-200 transition hover:bg-slate-700 disabled:opacity-40"
          >
            {t.nextMoment} →
          </button>
        </div>
      </div>

      <div className="grid grid-cols-2 gap-2 sm:grid-cols-3 lg:grid-cols-6">
        {moments.map((moment, idx) => {
          const styles = STYLE_BY_TYPE[moment.moment_type];
          const isSelected = idx === selectedIndex;
          return (
            <button
              key={moment.id}
              type="button"
              aria-pressed={isSelected}
              onClick={() => onSelect(idx)}
              className={`flex flex-col items-start rounded-xl border p-2.5 text-left transition ${
                isSelected ? styles.active : styles.idle
              }`}
            >
              <div className="flex w-full items-center justify-between">
                <span className={`rounded px-1.5 py-0.5 text-xs font-bold ${styles.badge}`}>
                  {moment.symbol}
                </span>
                <span className="font-mono text-xs text-slate-300">
                  {moment.timestamp_label}
                </span>
              </div>
              <span className="mt-2 line-clamp-1 text-xs font-medium">{moment.title}</span>
            </button>
          );
        })}
      </div>
    </section>
  );
}
