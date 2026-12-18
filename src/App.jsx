import { useMemo, useState } from "react";
import data from "./data/properties.json";
import { matches, reachInFilters, metroBars } from "./lib/reach.js";
import MultiSelect from "./components/MultiSelect.jsx";
import { parseBrief } from "./lib/brief.js";
import Drawer, { METROS } from "./components/Drawer.jsx";

const uniq = (k) => [...new Set(data.flatMap((p) => p[k].value))];
const STATES = [...new Set(data.flatMap((p) => p.geography.value))].filter((g) => g !== "National");
const OPTS = {
  platform: ["Android", "iOS", "Web", "CTV/Smart TV"], media: ["Display", "Video"], environment: ["App", "OTT", "CTV", "Web/mWeb"],
  geography: ["National", "Top 8 metros", ...STATES], category: uniq("category").sort(),
  language: ["Hindi", "English", "Tamil", "Telugu", "Kannada", "Malayalam", "Bengali", "Marathi", "Gujarati", "Punjabi", "Odia"],
  affinity: uniq("affinities").sort(), gender: ["male", "female", "unknown"],
  age: ["18-24", "25-34", "35-44", "45-54", "55+"], income: ["Premium", "Upper-Middle", "Middle", "Lower-Middle", "Value"],
};
const LABEL = { platform: "Platform", media: "Media type", environment: "Environment", geography: "Geography", category: "Content category", language: "Language", affinity: "Affinity", gender: "Gender", age: "Age", income: "Household income" };
const EMPTY = { platform: [], media: [], environment: [], geography: [], category: [], language: [], affinity: [], gender: [], age: [], income: [], floorMin: null, floorMax: null, showHidden: false };
const BRIEF = { ...EMPTY, media: ["Video"], geography: ["Top 8 metros"], language: ["Hindi", "English"], floorMax: 250, gender: ["female"], age: ["25-34"], income: ["Premium", "Upper-Middle"] };
const fmt = (n) => (n >= 1e6 ? (n / 1e6).toFixed(2) + "M" : n >= 1e3 ? (n / 1e3).toFixed(0) + "K" : String(n));
const pctOf = (p, k, keys) => keys.reduce((t, x) => t + p[k].value.pct[x], 0);

const COLS = [
  ["reach", "Reach (filtered)", (r) => r.reach], ["mau", "India MAU", (r) => r.p.mau_used], ["share", "% of India", (r) => r.reach / r.p.mau_used], ["cpm", "CPM (₹)", (r) => r.p.cpm_used],
  ["floor", "Floor (₹)", (r) => r.p.floor_cpm.value], ["female", "Female %", (r) => r.p.gender.value.pct.female], ["a2534", "25–34 %", (r) => r.p.age.value.pct["25-34"]],
  ["prem", "Premium+UM %", (r) => pctOf(r.p, "income", ["Premium", "Upper-Middle"])],
];

function csv(rows) {
  const head = ["Property", "Environment", "Media", "Languages", "Filtered reach", "India MAU", "CPM", "Floor CPM", "Female %", "25-34 %", "Premium+UM %"];
  const body = rows.map(({ p, reach }) => [p.name, p.environment.value.join("/"), p.media_type.value.join("/"), p.languages.value.join("/"), reach, p.mau_used, p.cpm_used, p.floor_cpm.value, p.gender.value.pct.female, p.age.value.pct["25-34"], pctOf(p, "income", ["Premium", "Upper-Middle"]).toFixed(1)]);
  const text = [head, ...body].map((r) => r.map((c) => `"${String(c).replaceAll('"', '""')}"`).join(",")).join("\n");
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([text], { type: "text/csv" })); a.download = "inventory-explorer.csv"; a.click();
}

export default function App() {
  const [draft, setDraft] = useState(BRIEF);
  const [applied, setApplied] = useState(BRIEF);
  const [sort, setSort] = useState({ key: "reach", dir: -1 });
  const [open, setOpen] = useState(null);
  const [method, setMethod] = useState(false);
  const [briefText, setBriefText] = useState("");
  const [seen, setSeen] = useState(null);
  const [short, setShort] = useState(new Set());
  const [onlyShort, setOnlyShort] = useState(false);
  const toggleShort = (id) => setShort((s) => { const n = new Set(s); n.has(id) ? n.delete(id) : n.add(id); return n; });
  const runBrief = () => { const { filters, seen } = parseBrief(briefText); setDraft(filters); setApplied(filters); setSeen(seen); };
  const set = (k) => (v) => setDraft((d) => ({ ...d, [k]: v }));
  const dirty = JSON.stringify(draft) !== JSON.stringify(applied);

  const rows = useMemo(() => {
    const col = COLS.find((c) => c[0] === sort.key)[2];
    const r = data.filter((p) => matches(p, applied) && (!onlyShort || short.has(p.property_id))).map((p) => ({ p, reach: reachInFilters(p, applied) }));
    return r.sort((a, b) => (col(a) - col(b)) * sort.dir || a.p.name.localeCompare(b.p.name));
  }, [applied, sort, onlyShort, short]);
  const avg = rows.length ? Math.round(rows.reduce((t, r) => t + r.p.cpm_used, 0) / rows.length) : null;
  const combined = rows.reduce((t, r) => t + r.reach, 0);
  const hidden = data.filter((p) => p.india_status !== "India");

  const activeKeys = Object.keys(OPTS).filter((k) => applied[k].length).concat(applied.floorMax != null || applied.floorMin != null ? ["floor"] : []);
  const loosen = useMemo(() => {
    if (rows.length) return [];
    return activeKeys.map((k) => {
      const f = k === "floor" ? { ...applied, floorMin: null, floorMax: null } : { ...applied, [k]: [] };
      return [k === "floor" ? "Floor CPM" : LABEL[k], data.filter((p) => matches(p, f)).length];
    }).filter((x) => x[1] > 0).sort((a, b) => b[1] - a[1]);
  }, [rows, applied]);

  const num = (k) => (e) => set(k)(e.target.value === "" ? null : +e.target.value);
  const chip = (k) => <MultiSelect key={k} label={LABEL[k]} options={OPTS[k]} value={draft[k]} onChange={set(k)} />;

  return (
    <div className="mx-auto max-w-[1500px] p-4 text-slate-800">
      <header className="flex items-center justify-between">
        <h1 className="text-xl font-semibold">SpendOptix · Discover Inventory</h1>
        <div className="flex gap-3 text-sm">
          <button className="text-blue-700 underline cursor-pointer" onClick={() => { setDraft(BRIEF); setApplied(BRIEF); }}>Load test brief</button>
          <button className="text-blue-700 underline cursor-pointer" onClick={() => setMethod(!method)}>Methodology</button>
        </div>
      </header>

      {method && (
        <div className="mt-3 rounded-lg border bg-slate-50 p-4 text-sm leading-relaxed">
          <p><b>Data.</b> 30 input rows merged into {data.length} properties (duplicates and name variants combined). {hidden.length} properties are flagged non-India or unverified and hidden unless you tick “Show flagged”.</p>
          <p className="mt-1"><b>Estimates.</b> Every derived value is labelled Known or Estimated with a method and confidence (open any row). Audience filters keep a property when the chosen segment is at least 80% of the India baseline share.</p>
          <p className="mt-1"><b>Data quality log.</b></p>
          <ul className="ml-4 list-disc">
            {data.filter((p) => p.source_rows.includes(";")).map((p) => <li key={p.property_id}>Merged: {p.notes}</li>)}
            {data.filter((p) => p.cpm_flag !== "ok").map((p) => <li key={p.property_id}>CPM outlier: {p.name} given ₹{p.cpm_original}, capped to ₹{p.cpm_used} ({p.cpm_flag})</li>)}
            {hidden.map((p) => <li key={p.property_id}>{p.india_status}: {p.name}, {p.india_evidence} ({p.india_confidence}). Hidden by default.</li>)}
          </ul>
          <p className="mt-1"><b>Reach.</b> Geography reach × gender share × age share × income share, assuming independence. Never below 1 for a live property.</p>
        </div>
      )}

      <section className="mt-3 rounded-xl border bg-white p-3">
        <div className="mb-3 flex flex-wrap items-center gap-2">
          <input value={briefText} onChange={(e) => setBriefText(e.target.value)} onKeyDown={(e) => e.key === "Enter" && runBrief()}
            placeholder="Paste a brief, e.g. Reach women 25–34 in metros, Hindi and English, premium video, under ₹250 CPM"
            className="min-w-64 flex-1 rounded-lg border px-3 py-1.5 text-sm" />
          <button onClick={runBrief} className="rounded-lg border border-blue-600 px-3 py-1.5 text-sm text-blue-700 cursor-pointer">Brief → filters</button>
          {seen && <span className="text-xs text-slate-500">Understood: {[...new Set(seen)].join(", ") || "nothing, try other words"}</span>}
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <span className="w-16 text-sm font-medium text-slate-500">Inventory</span>
          {["platform", "media", "environment", "geography", "category", "language"].map(chip)}
          <span className="flex items-center gap-1 rounded-full border border-slate-300 px-3 py-1 text-sm">Floor ₹
            <input type="number" placeholder="min" value={draft.floorMin ?? ""} onChange={num("floorMin")} className="w-14 border-b outline-none" />–
            <input type="number" placeholder="max" value={draft.floorMax ?? ""} onChange={num("floorMax")} className="w-14 border-b outline-none" /></span>
        </div>
        <div className="mt-2 flex flex-wrap items-center gap-2 border-t pt-2">
          <span className="w-16 text-sm font-medium text-slate-500">Audience</span>
          {["affinity", "gender", "age", "income"].map(chip)}
          <label className="ml-2 flex items-center gap-1 text-sm text-slate-600"><input type="checkbox" checked={draft.showHidden} onChange={(e) => set("showHidden")(e.target.checked)} />Show flagged ({hidden.length})</label>
          <div className="ml-auto flex items-center gap-3">
            <button className="text-sm text-blue-700 cursor-pointer" onClick={() => { setDraft(EMPTY); setApplied(EMPTY); }}>Clear all</button>
            <button onClick={() => setApplied(draft)} className={`rounded-full px-4 py-1.5 text-sm font-medium cursor-pointer ${dirty ? "bg-blue-600 text-white ring-2 ring-blue-300" : "bg-slate-200 text-slate-500"}`}>✓ Apply{dirty ? " *" : ""}</button>
          </div>
        </div>
      </section>

      <p className="mt-3 text-sm cursor-pointer"><b>{rows.length} properties match</b> · Avg CPM {avg ? `₹${avg}` : "–"} · Combined reach {fmt(combined)} (may overlap){dirty && <span className="ml-2 rounded bg-amber-100 px-2 py-0.5 text-amber-800">Filters changed. Press Apply.</span>}
        <button onClick={() => setOnlyShort(!onlyShort)} className={`ml-3 rounded-full border px-3 py-0.5 cursor-pointer ${onlyShort ? "border-blue-600 bg-blue-50 text-blue-800" : "text-slate-600"}`}>★ Shortlist ({short.size}){onlyShort ? " · showing only" : ""}</button></p>
      <div className="mt-1 flex flex-wrap gap-3 text-xs text-slate-600">{Object.entries(METROS).map(([m, c]) => <span key={m}><i className="mr-1 inline-block h-2 w-2 rounded-full" style={{ background: c }} />{m}</span>)}</div>

      {rows.length === 0 ? (
        <div className="mt-4 rounded-xl border border-dashed p-8 text-center">
          <p className="text-lg font-medium">No properties match these filters.</p>
          {loosen.length > 0 ? <p className="mt-2 text-sm text-slate-600">Try loosening: {loosen.slice(0, 4).map(([n, c]) => <button key={n} className="mx-1 rounded-full bg-blue-50 px-2 py-0.5 text-blue-800" onClick={() => { const k = Object.keys(LABEL).find((x) => LABEL[x] === n); const f = n === "Floor CPM" ? { ...draft, floorMin: null, floorMax: null } : { ...draft, [k]: [] }; setDraft(f); setApplied(f); }}>{n} ({c} would match)</button>)}</p>
            : <p className="mt-2 text-sm text-slate-600">Loosening any single filter is not enough. Use Clear all and add filters one at a time.</p>}
        </div>
      ) : (
        <div className="mt-2 overflow-x-auto rounded-xl border bg-white">
          <table className="w-full text-sm">
            <thead className="bg-slate-50 text-left text-xs text-slate-500">
              <tr>
                <th className="p-2 w-8">★</th><th className="p-2">Property</th><th className="p-2">Environment</th><th className="p-2">Media</th><th className="p-2">Language</th>
                {COLS.map(([k, n]) => <th key={k} onClick={() => setSort((s) => ({ key: k, dir: s.key === k ? -s.dir : -1 }))} className="cursor-pointer select-none p-2 text-right whitespace-nowrap">{n}{sort.key === k ? (sort.dir < 0 ? " ↓" : " ↑") : ""}</th>)}
              </tr>
            </thead>
            <tbody>
              {rows.map(({ p, reach }) => {
                const mb = metroBars(p, applied), tot = Object.values(mb).reduce((a, b) => a + b, 0) || 1;
                return (
                  <tr key={p.property_id} onClick={() => setOpen(p)} className="cursor-pointer border-t hover:bg-blue-50">
                    <td className="p-2" onClick={(e) => e.stopPropagation()}><input type="checkbox" checked={short.has(p.property_id)} onChange={() => toggleShort(p.property_id)} aria-label={`Shortlist ${p.name}`} /></td>
                    <td className="p-2"><div className="font-medium">{p.name}{p.india_status !== "India" && <span className="ml-1 rounded bg-amber-100 px-1 text-xs text-amber-800">{p.india_status}</span>}</div>
                      <div className="text-xs text-slate-500">{p.gender.confidence} confidence{p.source_rows.includes(";") ? " · merged" : ""}</div></td>
                    <td className="p-2">{p.environment.value.join(", ")}</td><td className="p-2">{p.media_type.value.join(", ")}</td>
                    <td className="p-2">{p.languages.value[0]}{p.languages.value.length > 1 ? ` +${p.languages.value.length - 1}` : ""}</td>
                    <td className="p-2 min-w-40"><div className="text-right font-medium tabular-nums">{fmt(reach)}</div>
                      <div className="mt-1 flex h-1.5 overflow-hidden rounded bg-slate-100">{Object.entries(mb).map(([m, v]) => <div key={m} style={{ width: `${(v / tot) * 100 * Math.min(1, reach / p.mau_used * 4)}%`, background: METROS[m] }} />)}</div></td>
                    <td className="p-2 text-right tabular-nums">{fmt(p.mau_used)}</td>
                    <td className="p-2 text-right tabular-nums">{((reach / p.mau_used) * 100).toFixed(1)}%</td>
                    <td className="p-2 text-right tabular-nums">{p.cpm_used}</td><td className="p-2 text-right tabular-nums">{p.floor_cpm.value}</td>
                    <td className="p-2 text-right tabular-nums">{p.gender.value.pct.female}</td><td className="p-2 text-right tabular-nums">{p.age.value.pct["25-34"]}</td>
                    <td className="p-2 text-right tabular-nums">{pctOf(p, "income", ["Premium", "Upper-Middle"]).toFixed(1)}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}
      <div className="mt-2 flex justify-between text-sm text-slate-600"><span>{rows.length} of {data.length} shown</span><button className="text-blue-700" onClick={() => csv(rows)} disabled={!rows.length}>Export CSV{onlyShort ? " (shortlist)" : ""}</button></div>
      {open && <Drawer p={open} filters={applied} onClose={() => setOpen(null)} />}
    </div>
  );
}