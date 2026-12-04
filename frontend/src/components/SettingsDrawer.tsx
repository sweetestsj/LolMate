import { MinimapSide } from "../api/types";
import { TranslationDict } from "../i18n/translations";

interface SettingsDrawerProps {
  open: boolean;
  minimapSide: MinimapSide;
  aiEnabled: boolean;
  t: TranslationDict;
  onChangeMinimapSide: (side: MinimapSide) => void;
  onToggleAi: () => void;
  onClose: () => void;
}

export function SettingsDrawer({
  open,
  minimapSide,
  aiEnabled,
  t,
  onChangeMinimapSide,
  onToggleAi,
  onClose,
}: SettingsDrawerProps) {
  if (!open) {
    return null;
  }

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/75 p-4 backdrop-blur-xs"
      role="dialog"
      aria-modal="true"
      aria-label={t.settingsTitle}
    >
      <div className="w-full max-w-md rounded-2xl border border-slate-700 bg-slate-900 p-5 shadow-2xl">
        <div className="flex items-center justify-between">
          <h2 className="text-base font-bold text-white">{t.settingsTitle}</h2>
          <button
            type="button"
            onClick={onClose}
            className="rounded-lg border border-slate-700 bg-slate-800 px-3 py-1 text-xs font-medium text-slate-200 hover:bg-slate-700"
          >
            {t.settingsClose}
          </button>
        </div>

        <div className="mt-5 flex flex-col gap-4">
          <div>
            <div className="text-xs font-semibold uppercase tracking-wider text-slate-400">
              {t.minimapSideLabel}
            </div>
            <div className="mt-2 grid grid-cols-2 gap-2">
              <button
                type="button"
                onClick={() => onChangeMinimapSide("right")}
                className={`rounded-lg border px-3 py-2 text-xs font-semibold transition ${
                  minimapSide === "right"
                    ? "border-sky-400 bg-sky-500/20 text-sky-200"
                    : "border-slate-700 bg-slate-950 text-slate-300 hover:border-slate-500"
                }`}
              >
                {t.minimapRight}
              </button>
              <button
                type="button"
                onClick={() => onChangeMinimapSide("left")}
                className={`rounded-lg border px-3 py-2 text-xs font-semibold transition ${
                  minimapSide === "left"
                    ? "border-sky-400 bg-sky-500/20 text-sky-200"
                    : "border-slate-700 bg-slate-950 text-slate-300 hover:border-slate-500"
                }`}
              >
                {t.minimapLeft}
              </button>
            </div>
          </div>

          <label className="flex cursor-pointer items-start gap-3 rounded-xl border border-slate-800 bg-slate-950/70 p-3">
            <input
              type="checkbox"
              checked={aiEnabled}
              onChange={onToggleAi}
              className="mt-0.5 h-4 w-4 rounded border-slate-600 bg-slate-800 accent-sky-500"
            />
            <div>
              <div className="text-xs font-semibold text-white">{t.aiToggleLabel}</div>
              <div className="mt-0.5 text-xs text-slate-400">{t.aiToggleHint}</div>
            </div>
          </label>
        </div>
      </div>
    </div>
  );
}
