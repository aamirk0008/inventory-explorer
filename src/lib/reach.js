// Filter matching and reach rules. Used by the UI and the tests. All audience values are estimates.
export const BASE_G = { male: 59.8, female: 32.2, unknown: 8 };            // India internet-user baseline (estimate)
export const BASE_AGE = { "18-24": 22, "25-34": 31, "35-44": 23, "45-54": 14, "55+": 10 };
export const BASE_INC = { Premium: 6, "Upper-Middle": 14, Middle: 30, "Lower-Middle": 28, Value: 22 };
export const MIN_INDEX = 0.8;   // an audience filter keeps a property only if the chosen segment is >= 80% of its India baseline share

const any = (sel, vals) => !sel?.length || sel.some((s) => vals.includes(s));
const sumSel = (pct, sel) => sel.reduce((t, k) => t + (pct[k] ?? 0), 0);

export function audienceOk(p, f) {
  const dims = [["gender", BASE_G], ["age", BASE_AGE], ["income", BASE_INC]];
  return dims.every(([k, base]) => !f[k]?.length || sumSel(p[k].value.pct, f[k]) >= MIN_INDEX * sumSel(base, f[k]));
}
export function matches(p, f) {
  if (!f.showHidden && p.india_status !== "India") return false;
  const geo = p.geography.value;
  const geoOk = !f.geography?.length || f.geography.some((g) =>
    g === "National" ? geo.includes("National") : g === "Top 8 metros" ? true : geo.includes("National") || geo.includes(g));
  const fl = p.floor_cpm.value;
  return any(f.platform, p.platform.value) && any(f.media, p.media_type.value) && any(f.environment, p.environment.value)
    && geoOk && any(f.category, p.category.value) && any(f.language, p.languages.value) && any(f.affinity, p.affinities.value)
    && (f.floorMin == null || fl >= f.floorMin) && (f.floorMax == null || fl <= f.floorMax) && audienceOk(p, f);
}
export function audienceFactor(p, f) {
  const part = (k) => (f[k]?.length ? sumSel(p[k].value.pct, f[k]) / 100 : 1);
  return part("gender") * part("age") * part("income");   // independence assumption, stated in the UI
}
export function geoReach(p, f) {
  const sel = f.geography ?? [];
  if (!sel.length || sel.includes("National")) return p.mau_used;
  let t = 0;
  for (const g of sel) t += g === "Top 8 metros" ? p.mau_used * p.metro_share.value : (p.state_split.value.counts[g] ?? 0);
  return Math.min(p.mau_used, t);
}
export const reachInFilters = (p, f) => Math.max(1, Math.round(geoReach(p, f) * audienceFactor(p, f)));   // never zero
export function metroBars(p, f) {
  const k = audienceFactor(p, f), c = p.metro_split.value.counts;
  return Object.fromEntries(Object.entries(c).map(([m, v]) => [m, Math.round(v * k)]));
}
export function summarize(rows, f) {
  const res = rows.filter((p) => matches(p, f));
  const sorted = res.map((p) => ({ p, reach: reachInFilters(p, f) })).sort((a, b) => b.reach - a.reach);
  return { count: sorted.length, avgCpm: sorted.length ? Math.round(sorted.reduce((t, r) => t + r.p.cpm_used, 0) / sorted.length) : null,
           combinedReach: sorted.reduce((t, r) => t + r.reach, 0), rows: sorted };
}
