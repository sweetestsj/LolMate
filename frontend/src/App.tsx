import { useState } from "react";
import { Language, TRANSLATIONS } from "./i18n/translations";

export function App() {
  const [lang, setLang] = useState<Language>("en");
  const t = TRANSLATIONS[lang];

  return (
    <main className="mx-auto flex min-h-screen max-w-4xl flex-col justify-center gap-6 px-6 py-12">
      <header className="flex items-center justify-between gap-4">
        <div>
          <span className="inline-flex items-center rounded-full border border-emerald-500/40 bg-emerald-500/10 px-3 py-1 text-xs font-medium text-emerald-300">
            {t.riotSafeBadge}
          </span>
          <h1 className="mt-3 text-3xl font-bold tracking-tight text-white">{t.title}</h1>
          <p className="mt-1 text-sm text-slate-300">{t.subtitle}</p>
        </div>

        <div className="inline-flex rounded-lg border border-slate-800 bg-slate-900 p-1" role="group" aria-label="Language selector">
          <button
            type="button"
            onClick={() => setLang("en")}
            className={`rounded-md px-3 py-1.5 text-xs font-semibold transition ${
              lang === "en" ? "bg-sky-500 text-slate-950" : "text-slate-300 hover:text-white"
            }`}
          >
            EN
          </button>
          <button
            type="button"
            onClick={() => setLang("ko")}
            className={`rounded-md px-3 py-1.5 text-xs font-semibold transition ${
              lang === "ko" ? "bg-sky-500 text-slate-950" : "text-slate-300 hover:text-white"
            }`}
          >
            한국어
          </button>
        </div>
      </header>

      <section className="grid grid-cols-1 gap-3 sm:grid-cols-3">
        <div className="rounded-xl border border-rose-500/30 bg-rose-500/10 p-4">
          <div className="text-lg font-bold text-rose-400">??</div>
          <div className="mt-1 text-sm font-medium text-rose-100">{t.hardBlunder}</div>
        </div>
        <div className="rounded-xl border border-amber-500/30 bg-amber-500/10 p-4">
          <div className="text-lg font-bold text-amber-400">?</div>
          <div className="mt-1 text-sm font-medium text-amber-100">{t.softBlunder}</div>
        </div>
        <div className="rounded-xl border border-emerald-500/30 bg-emerald-500/10 p-4">
          <div className="text-lg font-bold text-emerald-400">✓</div>
          <div className="mt-1 text-sm font-medium text-emerald-100">{t.bestPlay}</div>
        </div>
      </section>

      <p className="text-xs text-slate-400">{t.milestoneNotice}</p>
    </main>
  );
}

export default App;
