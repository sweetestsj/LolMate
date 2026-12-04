import { CoachingMoment } from "../api/types";
import { TranslationDict } from "../i18n/translations";

interface FrameWithMinimapProps {
  moment: CoachingMoment;
  t: TranslationDict;
}

export function FrameWithMinimap({ moment, t }: FrameWithMinimapProps) {
  const snap = moment.stats_snapshot;
  const goldDiffLabel = `${snap.gold_diff >= 0 ? "+" : ""}${snap.gold_diff}g`;

  return (
    <section className="grid grid-cols-1 gap-4 lg:grid-cols-[1fr_280px]">
      <div className="overflow-hidden rounded-2xl border border-slate-800 bg-slate-900">
        <div className="flex items-center justify-between border-b border-slate-800 px-4 py-2 text-xs text-slate-400">
          <span>{t.frameHeading}</span>
          <span className="font-mono text-slate-300">{moment.timestamp_label}</span>
        </div>
        <div className="aspect-video w-full bg-slate-950">
          {moment.frame_url ? (
            <img
              src={moment.frame_url}
              alt={`${moment.title} (${moment.timestamp_label})`}
              className="h-full w-full object-cover"
            />
          ) : (
            <div className="flex h-full items-center justify-center text-xs text-slate-500">
              {moment.timestamp_label}
            </div>
          )}
        </div>
      </div>

      <div className="flex flex-col gap-3">
        <div className="overflow-hidden rounded-2xl border border-slate-800 bg-slate-900">
          <div className="border-b border-slate-800 px-3.5 py-2 text-xs font-medium text-slate-400">
            {t.minimapHeading}
          </div>
          <div className="aspect-square w-full bg-slate-950 p-2">
            {moment.minimap_url ? (
              <img
                src={moment.minimap_url}
                alt={`${t.minimapHeading} ${moment.timestamp_label}`}
                className="h-full w-full rounded-lg border border-slate-700 object-cover"
              />
            ) : null}
          </div>
        </div>

        <div className="grid grid-cols-2 gap-2 rounded-2xl border border-slate-800 bg-slate-900 p-3 text-xs">
          <div className="rounded-lg bg-slate-950/70 p-2">
            <div className="text-slate-400">{t.goldDiff}</div>
            <div
              className={`mt-0.5 font-mono text-sm font-bold ${
                snap.gold_diff >= 0 ? "text-emerald-400" : "text-rose-400"
              }`}
            >
              {goldDiffLabel}
            </div>
          </div>
          <div className="rounded-lg bg-slate-950/70 p-2">
            <div className="text-slate-400">{t.unspentGold}</div>
            <div className="mt-0.5 font-mono text-sm font-bold text-amber-300">
              {snap.unspent_gold}g
            </div>
          </div>
          <div className="rounded-lg bg-slate-950/70 p-2">
            <div className="text-slate-400">{t.cs}</div>
            <div className="mt-0.5 font-mono text-sm font-bold text-slate-100">{snap.cs}</div>
          </div>
          <div className="rounded-lg bg-slate-950/70 p-2">
            <div className="text-slate-400">{t.level}</div>
            <div className="mt-0.5 font-mono text-sm font-bold text-slate-100">{snap.level}</div>
          </div>
        </div>
      </div>
    </section>
  );
}
