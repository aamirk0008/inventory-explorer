import fs from "node:fs";
import assert from "node:assert";
import { summarize, matches, reachInFilters, metroBars } from "../src/lib/reach.js";
const data = JSON.parse(fs.readFileSync(new URL("../data/properties_final.json", import.meta.url)));
const M = (n) => (n / 1e6).toFixed(2) + "M";
const brief = { media: ["Video"], geography: ["Top 8 metros"], language: ["Hindi", "English"], floorMax: 250,
                gender: ["female"], age: ["25-34"], income: ["Premium", "Upper-Middle"] };
for (const [label, f] of [["Test brief (premium = Premium + Upper-Middle income)", brief], ["Same without the income filter", { ...brief, income: [] }]]) {
  const s = summarize(data, f);
  console.log(`\n${label}: ${s.count} match, avg CPM ₹${s.avgCpm}, combined reach ${M(s.combinedReach)} (may overlap)`);
  s.rows.forEach(({ p, reach }) => console.log(`  ${p.name.padEnd(16)} ${p.environment.value.join("+").padEnd(10)} reach ${M(reach).padStart(7)} of ${M(p.mau_used).padStart(8)}  CPM ${p.cpm_used}  floor ${p.floor_cpm.value}  ${p.languages.value.length} languages`));
}
// invariants over random filter combinations
const pick = (a, n) => a.filter(() => Math.random() < n);
let tested = 0;
for (let i = 0; i < 3000; i++) {
  const f = { showHidden: Math.random() < 0.5, geography: pick(["National", "Top 8 metros", "Uttar Pradesh", "Tamil Nadu"], 0.3),
    language: pick(["Hindi", "English", "Tamil", "Telugu"], 0.3), media: pick(["Video", "Display"], 0.4),
    gender: pick(["male", "female"], 0.3), age: pick(["18-24", "25-34", "35-44"], 0.3), income: pick(["Premium", "Upper-Middle"], 0.3) };
  for (const p of data) if (matches(p, f)) {
    const r = reachInFilters(p, f); assert(r >= 1 && r <= p.mau_used, `${p.name} ${r}`); tested++;
    assert(p.floor_cpm.value <= p.cpm_original);
  }
}
const j = data.find((p) => p.name === "JioHotstar"), tf = { language: ["Tamil"] }, tel = { language: ["Telugu"] };
assert(matches(j, tf) && matches(j, tel), "JioHotstar must match Tamil and Telugu");
const f2 = { geography: ["Top 8 metros"], gender: ["female"], age: ["25-34"] };
const bars = metroBars(j, f2), total = Object.values(bars).reduce((a, b) => a + b, 0);
assert(Math.abs(total - reachInFilters(j, f2)) <= 8, "metro bars add up to the reach (rounding only)");
console.log(`\n${tested} (property, filter) combinations satisfied: reach >= 1, <= MAU, floor <= CPM. JioHotstar matches Tamil and Telugu.`);
