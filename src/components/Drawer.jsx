import { useState } from "react";
import { reachInFilters, audienceFactor, metroBars } from "../lib/reach.js";

export const METROS = { Mumbai: "#3b82f6", Delhi: "#f97316", Bengaluru: "#10b981", Hyderabad: "#1e3a8a", Chennai: "#ec4899", Pune: "#16a34a", Kolkata: "#6366f1", Ahmedabad: "#f87171" };
const fmt = (n) => (n >= 1e6 ? (n / 1e6).toFixed(2) + "M" : n >= 1e3 ? (n / 1e3).toFixed(1) + "K" : String(n));
const Tag = ({ f }) => (
  <span className="ml-2 text-xs font-normal text-slate-500">{f.status} · {f.confidence}</span>
);

function Bars({ title, field, order, labels, reach, factor, filterKeys = [] }) {
  return (
    <section className="mt-5">
      <h3 className="text-sm font-semibold">{title}<Tag f={field} /></h3>
      {order.map((k) => {
        const pct = field.value.pct[k], on = filterKeys.includes(k);
        return (
          <div key={k} className="mt-1.5 flex items-center gap-2 text-sm">
            <span className="w-32 shrink-0">{labels?.[k] ?? k}</span>
            <div className="h-2 flex-1 rounded bg-slate-100"><div className={`h-2 rounded ${on ? "bg-blue-600" : "bg-blue-300"}`} style={{ width: `${pct}%` }} /></div>
            <span className="w-16 text-right tabular-nums text-slate-500">{fmt(reach * pct / 100)}</span>
            <span className="w-12 text-right font-medium tabular-nums">{pct}%</span>
          </div>
        );
      })}
    </section>
  );
}

export default function Drawer({ p, filters, onClose }) {
  const [budget, setBudget] = useState(500000);
  const reach = reachInFilters(p, filters), k = audienceFactor(p, filters), mb = metroBars(p, filters);
  const metroTotal = Object.values(mb).reduce((a, b) => a + b, 0) || 1;
  const imps = (budget / p.cpm_used) * 1000;
  const rows = [["Platform", p.platform], ["Media type", p.media_type], ["Environment", p.environment], ["Geography", p.geography],
    ["Category", p.category], ["Languages", p.languages], ["Floor CPM", p.floor_cpm], ["Affinities", p.affinities], ["Metro share", p.metro_share]];
  return (
    <div className="fixed inset-0 z-30 flex justify-end bg-black/30" onClick={onClose}>
      <aside className="h-full w-full max-w-xl overflow-auto bg-white p-5 shadow-xl" onClick={(e) => e.stopPropagation()}>
        <div className="flex items-start justify-between">
          <div>
            <h2 className="text-xl font-semibold">{p.name}</h2>
            <p className="text-sm text-slate-500">{p.environment.value.join(", ")} · {p.media_type.value.join(", ")} · {p.languages.value.slice(0, 2).join(", ")}{p.languages.value.length > 2 ? ` +${p.languages.value.length - 2}` : ""}</p>
          </div>
          <button onClick={onClose} className="text-2xl leading-none text-slate-500 cursor-pointer" aria-label="Close">×</button>
        </div>
        {p.india_status !== "India" && <p className="mt-3 rounded bg-amber-50 p-2 text-sm text-amber-800">Flagged {p.india_status} ({p.india_confidence}): {p.india_evidence}. Hidden from results by default.</p>}
        {p.cpm_flag !== "ok" && <p className="mt-3 rounded bg-amber-50 p-2 text-sm text-amber-800">CPM flag: {p.cpm_flag}. Given ₹{p.cpm_original}, used ₹{p.cpm_used}.</p>}
        {(() => {
          const L = { platform: "Platform", media: "Media", environment: "Environment", geography: "Geography", category: "Category", language: "Language", affinity: "Affinity" };
          const own = { platform: p.platform.value, media: p.media_type.value, environment: p.environment.value, geography: p.geography.value, category: p.category.value, language: p.languages.value, affinity: p.affinities.value };
          const lines = Object.keys(own).filter((k) => filters[k]?.length).map((k) => `${L[k]}: ${filters[k].filter((v) => own[k].includes(v) || (k === "geography" && v === "Top 8 metros")).join(" / ")}`);
          const aud = [["gender", p.gender, "Gender"], ["age", p.age, "Age"], ["income", p.income, "Income"]].filter(([k]) => filters[k]?.length)
            .map(([k, f, n]) => `${n} ${filters[k].join(" + ")}: ${filters[k].reduce((t, x) => t + f.value.pct[x], 0).toFixed(1)}% of users`);
          const all = [...lines, ...aud, filters.floorMax != null ? `Floor ₹${p.floor_cpm.value} ≤ ₹${filters.floorMax}` : null].filter(Boolean);
          return all.length ? <div className="mt-4 rounded-lg border border-blue-200 bg-blue-50 p-3 text-sm"><b>Why it is in the plan</b><ul className="mt-1 list-disc pl-5 text-slate-700">{all.map((x) => <li key={x}>{x}</li>)}</ul></div> : null;
        })()}
        <div className="mt-4 grid grid-cols-2 gap-3">
          <div className="rounded-lg bg-slate-100 p-3"><div className="text-xs text-slate-500">Reach in current filters</div><div className="text-2xl font-semibold text-blue-700">{fmt(reach)}</div></div>
          <div className="rounded-lg bg-slate-100 p-3"><div className="text-xs text-slate-500">Max reach (India MAU)</div><div className="text-2xl font-semibold">{fmt(p.mau_used)}</div><div className="text-xs text-slate-500">{p.mau_basis}</div></div>
        </div>
        <section className="mt-5">
          <h3 className="text-sm font-semibold">Top 8 metros (filtered)<Tag f={p.metro_split} /></h3>
          <div className="mt-2 flex h-3 overflow-hidden rounded bg-slate-100">
            {Object.entries(mb).map(([m, v]) => <div key={m} title={`${m}: ${fmt(v)}`} style={{ width: `${(v / metroTotal) * 100}%`, background: METROS[m] }} />)}
          </div>
          <div className="mt-2 grid grid-flow-col grid-cols-2 grid-rows-4 gap-x-6 text-xs">
            {Object.entries(mb).map(([m, v]) => <div key={m} className="flex justify-between"><span><i className="mr-1 inline-block h-2 w-2 rounded-full" style={{ background: METROS[m] }} />{m}</span><span className="tabular-nums">{fmt(v)}</span></div>)}
          </div>
        </section>
        <Bars title="Gender" field={p.gender} order={["male", "female", "unknown"]} labels={{ male: "Male", female: "Female", unknown: "Unknown" }} reach={reach} factor={k} filterKeys={filters.gender} />
        <Bars title="Age" field={p.age} order={["18-24", "25-34", "35-44", "45-54", "55+"]} reach={reach} factor={k} filterKeys={filters.age} />
        <Bars title="Household income (monthly)" field={p.income} order={["Premium", "Upper-Middle", "Middle", "Lower-Middle", "Value"]}
          labels={{ Premium: "Premium ₹1L+", "Upper-Middle": "Upper-Mid ₹60–99K", Middle: "Middle ₹30–59K", "Lower-Middle": "Lower-Mid ₹15–29K", Value: "Value <₹15K" }} reach={reach} factor={k} filterKeys={filters.income} />
        <section className="mt-5">
          <h3 className="text-sm font-semibold">Budget estimate</h3>
          <label className="mt-1 block text-sm">Budget ₹ <input type="number" value={budget} onChange={(e) => setBudget(+e.target.value || 0)} className="w-32 rounded border px-2 py-1" /></label>
          <p className="mt-1 text-sm text-slate-600">≈ {fmt(imps)} impressions at CPM ₹{p.cpm_used} (budget ÷ CPM × 1,000)</p>
        </section>
        <section className="mt-5">
          <h3 className="text-sm font-semibold">How each value was derived</h3>
          <div className="mt-2 divide-y rounded border text-sm">
            {rows.map(([n, f]) => (
              <div key={n} className="p-2">
                <div className="flex justify-between"><b>{n}</b><span className="text-xs text-slate-500">{f.status} · {f.confidence}</span></div>
                <div className="text-slate-700">{Array.isArray(f.value) ? f.value.join(", ") : n === "Metro share" ? `${(f.value * 100).toFixed(1)}%` : `₹${f.value}`}</div>
                <div className="text-xs text-slate-500">{f.method}</div>
              </div>
            ))}
            {[["Gender", p.gender], ["Age", p.age], ["Income", p.income]].map(([n, f]) => (
              <div key={n} className="p-2"><div className="flex justify-between"><b>{n}</b><span className="text-xs text-slate-500">{f.status} · {f.confidence}</span></div><div className="text-xs text-slate-500">{f.method}</div></div>
            ))}
          </div>
          <p className="mt-2 text-xs text-slate-500">Reach in filters = geography reach × gender share × age share × income share (independence assumed). Never below 1.</p>
          {p.notes && <p className="mt-2 text-xs text-slate-500">Data notes: {p.notes}</p>}
        </section>
      </aside>
    </div>
  );
}