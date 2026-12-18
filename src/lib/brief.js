// Turns a pasted brief into filters. Keyword rules only, no AI: what it understood is shown to the planner.
const LANGS = ["Hindi", "English", "Tamil", "Telugu", "Kannada", "Malayalam", "Bengali", "Marathi", "Gujarati", "Punjabi", "Odia"];
const CATS = ["Sports", "News", "Kids", "Entertainment", "Music", "Regional", "Finance", "Lifestyle", "Gaming", "Education", "Shopping", "Utilities"];
const STATES = ["Tamil Nadu", "Kerala", "Andhra Pradesh", "Telangana", "Karnataka", "Maharashtra"];
const AFF = { cricket: "Cricket fans", movie: "Movie buffs", auto: "Auto intenders", parent: "Young parents", student: "Students", investor: "Investors", music: "Music lovers" };

export function parseBrief(text) {
  const t = " " + text.toLowerCase().replace(/[–—]/g, "-") + " ";
  const f = { platform: [], media: [], environment: [], geography: [], category: [], language: [], affinity: [], gender: [], age: [], income: [], floorMin: null, floorMax: null, showHidden: false };
  const seen = [];
  const add = (k, v, why) => { if (!f[k].includes(v)) { f[k].push(v); seen.push(why); } };
  if (/\b(women|woman|female|ladies)\b/.test(t)) add("gender", "female", "women");
  if (/\b(men|man|male)\b/.test(t) && !/\bwomen\b/.test(t)) add("gender", "male", "men");
  for (const a of ["18-24", "25-34", "35-44", "45-54"]) if (t.includes(a)) add("age", a, a);
  if (/\b55\s?\+|55-64|55 and above/.test(t)) add("age", "55+", "55+");
  if (/metro/.test(t)) add("geography", "Top 8 metros", "metros");
  if (/\b(pan.?india|national|all india)\b/.test(t)) add("geography", "National", "national");
  STATES.forEach((s) => t.includes(s.toLowerCase()) && add("geography", s, s));
  LANGS.forEach((l) => t.includes(l.toLowerCase()) && add("language", l, l));
  CATS.forEach((c) => new RegExp(`\\b${c.toLowerCase()}\\b`).test(t) && add("category", c, c));
  Object.entries(AFF).forEach(([k, v]) => t.includes(k) && add("affinity", v, v));
  if (/\b(premium|affluent|high.?income|upper.?middle)\b/.test(t)) { add("income", "Premium", "premium"); add("income", "Upper-Middle", "premium"); }
  if (/\bvideo\b/.test(t)) add("media", "Video", "video");
  if (/\bdisplay\b/.test(t)) add("media", "Display", "display");
  if (/\bott\b/.test(t)) add("environment", "OTT", "OTT");
  if (/\bctv\b|smart tv|connected tv/.test(t)) add("environment", "CTV", "CTV");
  if (/\bandroid\b/.test(t)) add("platform", "Android", "Android");
  if (/\bios\b|iphone/.test(t)) add("platform", "iOS", "iOS");
  const m = t.match(/(?:under|below|less than|max(?:imum)?|upto|up to|<=?|≤)\s*(?:rs\.?|inr|₹)?\s*(\d{2,4})/);
  if (m) { f.floorMax = +m[1]; seen.push(`floor ≤ ₹${m[1]}`); }
  return { filters: f, seen };
}