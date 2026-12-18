import data from "./data/properties.json";
import { summarize } from "./lib/reach.js";

// Step 6a placeholder: proves the data and reach rules are wired into the app.
const brief = { media: ["Video"], geography: ["Top 8 metros"], language: ["Hindi", "English"], floorMax: 250,
                gender: ["female"], age: ["25-34"], income: ["Premium", "Upper-Middle"] };

export default function App() {
  const s = summarize(data, brief);
  return (
    <main className="mx-auto max-w-3xl p-6">
      <h1 className="text-2xl font-semibold">SpendOptix Inventory Explorer</h1>
      <p className="mt-2 text-slate-600">{data.length} properties loaded. Test brief: {s.count} match, avg CPM ₹{s.avgCpm}.</p>
      <ul className="mt-4 divide-y rounded border">
        {s.rows.map(({ p, reach }) => (
          <li key={p.property_id} className="flex justify-between p-3">
            <span>{p.name}</span><span className="tabular-nums">{(reach / 1e6).toFixed(2)}M</span>
          </li>
        ))}
      </ul>
    </main>
  );
}
