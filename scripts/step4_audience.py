"""Step 4: audience splits (gender, age, household income) and affinities for each property.
Method: category archetype -> brand gender prior -> price-tier and language adjustments -> shrink toward the India
internet-user baseline (more for larger properties) -> largest-remainder rounding (tenths of a percent).
All values are estimates; no first-party audience data exists. Run: python3 scripts/step4_audience.py"""
import csv, json, itertools

AGES = ["18-24","25-34","35-44","45-54","55+"]
INC = ["Premium","Upper-Middle","Middle","Lower-Middle","Value"]
BASE_AGE = [22,31,23,14,10]; BASE_INC = [6,14,30,28,22]; BASE_F = 35   # India internet-user baseline (estimate)
AGE = {"Sports":[20,34,24,13,9], "News":[15,28,25,17,15], "Ent_OTT":[24,36,22,11,7], "Ent_CTV":[14,28,28,18,12],
       "Finance":[10,32,28,17,13], "Education":[30,20,30,14,6], "Drama":[22,34,24,13,7]}
FEM = {"Sports":25, "News":35, "Ent_OTT":44, "Ent_CTV":46, "Finance":20, "Education":50, "Drama":64}
FEM_PRIOR = {"Cricbuzz":18,"Moneycontrol":17,"JioHotstar":40,"ZEE5":47,"Sun NXT":47,"Aaj Tak":30,"NewsBytes":38,
 "Navbharat Times":33,"Live Hindustan":33,"Jagran":34,"Hindustan Times":34,"Eenadu":36,"LearnCBSE":52,"DramaBox":66,
 "Soda Reels":63,"Fun Drama":62,"Viki":60,"Plex":38,"MovieArk":36}
INCV = {"OTT_paid":[12,22,34,22,10], "OTT_free":[7,16,32,27,18], "CTV_premium":[20,28,32,15,5], "CTV_mid":[12,22,34,23,9],
        "CTV_budget":[7,17,33,29,14], "Web_news":[8,18,32,26,16], "Web_finance":[18,28,32,16,6], "Web_edu":[6,15,31,28,20]}
INC_KEY = {"JioHotstar":"OTT_paid","ZEE5":"OTT_paid","Sun NXT":"OTT_paid","Viki":"OTT_paid","JioTV+":"OTT_free","DramaBox":"OTT_free",
 "Soda Reels":"OTT_free","Fun Drama":"OTT_free","Plex":"OTT_free","Samsung TV Plus":"CTV_premium","Jio Setup Box":"CTV_mid",
 "Xiaomi TV+":"CTV_budget","Coolita":"CTV_budget","TCL Channel":"CTV_mid","MovieArk":"CTV_budget","BrowseHere":"CTV_budget",
 "Moneycontrol":"Web_finance","LearnCBSE":"Web_edu","Aaj Tak":"Web_news"}
# Brand reader-profile tilts (income tilt, age shift in points from 45+ to 18-34); documented priors, not data.
TILT = {"Navbharat Times": (0.12, 3), "Live Hindustan": (-0.10, -3), "Jagran": (-0.05, -2), "Hindustan Times": (0.10, 2),
        "Eenadu": (-0.05, -3), "Cricbuzz": (0.0, 2), "NewsBytes": (0.05, 4)}
UNK = {"OTT":4,"CTV":12,"Web/mWeb":8}
DRAMA = {"DramaBox","Soda Reels","Fun Drama","Viki"}
def norm(v): s = sum(v); return [x * 100 / s for x in v]
def lrm(vals, total):
    """Largest-remainder rounding of non-negative vals (summing to `total` in real terms) to integers summing to total."""
    s = sum(vals); raw = [v * total / s for v in vals]; fl = [int(x) for x in raw]
    for i in sorted(range(len(raw)), key=lambda i: raw[i] - fl[i], reverse=True)[:total - sum(fl)]: fl[i] += 1
    return fl
def mean(vs): return [sum(c) / len(c) for c in zip(*vs)]

out = []
for o in json.load(open("data/properties_step3.json", encoding="utf-8")):
    name, mau = o["name"], o["mau_used"]
    cats = o["category"]["value"]; envs = o["environment"]["value"]; langs = o["languages"]["value"]
    ctv = "CTV" in envs; web = "Web/mWeb" in envs
    keys = []
    for c in cats:
        if name in DRAMA: keys.append("Drama")
        elif c in ("Sports","News","Finance","Education"): keys.append(c)
        else: keys.append("Ent_CTV" if ctv and not (set(envs) & {"App","OTT"}) else "Ent_OTT")
    if ctv and set(envs) & {"App","OTT"} and "Ent_OTT" in keys: keys.append("Ent_CTV")   # app + TV: add the TV audience
    keys = list(dict.fromkeys(keys))
    age = mean([AGE[k] for k in keys]); fem = FEM_PRIOR.get(name, mean([[FEM[k]] for k in keys])[0])
    inc = INCV[INC_KEY.get(name, "Web_news" if web else "OTT_free")][:]
    # price-tier adjustment (CPM vs the median-priced inventory of the same environment)
    tier = {"Web/mWeb":70,"CTV":220,"OTT":155}[("Web/mWeb" if web and not (set(envs) & {"App","OTT","CTV"}) else "CTV" if ctv and not (set(envs) & {"App","OTT"}) else "OTT")]
    t = max(-0.4, min(0.4, o["cpm_used"] / tier - 1))
    inc = [x * m for x, m in zip(inc, [1+1.2*t, 1+0.8*t, 1+0.2*t, 1-0.5*t, 1-1.0*t])]
    if langs == ["English"]: inc = [x * m for x, m in zip(inc, [1.25,1.15,1,0.9,0.8])]
    if langs == ["Hindi"]: inc = [x * m for x, m in zip(inc, [0.9,0.95,1,1.05,1.1])]
    if set(langs) <= {"Tamil","Telugu","Kannada","Malayalam","Marathi","Bengali"} and len(langs) <= 5:
        inc = [x * m for x, m in zip(inc, [0.95,1,1.05,1.05,0.95])]
    s_inc, a_sh = TILT.get(name, (0.0, 0))
    inc = [x * m for x, m in zip(inc, [1+1.2*s_inc, 1+0.8*s_inc, 1+0.2*s_inc, 1-0.5*s_inc, 1-1.0*s_inc])]
    age = [age[0]+a_sh*0.4, age[1]+a_sh*0.6, age[2], age[3]-a_sh*0.4, age[4]-a_sh*0.6]
    lam = 0.4 * mau / (mau + 30_000_000)     # larger properties look more like the national internet audience
    age = norm([(1-lam)*a + lam*b for a, b in zip(norm(age), BASE_AGE)])
    inc = norm([(1-lam)*a + lam*b for a, b in zip(norm(inc), BASE_INC)])
    fem = (1-lam)*fem + lam*BASE_F
    pure = [UNK[e] for e in ("OTT","CTV","Web/mWeb") if (e in envs or (e == "OTT" and "App" in envs))]
    unk = sum(pure) / len(pure)
    g = [(100-unk)*(100-fem)/100, (100-unk)*fem/100, unk]               # male, female, unknown
    g10, a10, i10 = lrm(g, 1000), lrm(age, 1000), lrm(inc, 1000)
    gc, ac, ic = lrm(g10, mau), lrm(a10, mau), lrm(i10, mau)
    strong = any(k in ("Sports","News","Finance","Drama") for k in keys)
    gm = f"Archetype ({', '.join(keys)}) with brand prior, shrunk toward India internet baseline (weight {lam:.2f})"
    out.append({**o,
      "gender": {"value": {"pct": dict(zip(["male","female","unknown"], [x/10 for x in g10])), "counts": dict(zip(["male","female","unknown"], gc))},
                 "status": "Estimated", "method": gm + f"; unknown share {unk:.0f}% for shared or logged-out use", "confidence": "Medium" if strong else "Low"},
      "age": {"value": {"pct": dict(zip(AGES, [x/10 for x in a10])), "counts": dict(zip(AGES, ac))}, "status": "Estimated",
              "method": gm + "; describes users 18+", "confidence": "Medium" if strong else "Low"},
      "income": {"value": {"pct": dict(zip(INC, [x/10 for x in i10])), "counts": dict(zip(INC, ic))}, "status": "Estimated",
                 "method": f"Environment benchmark ({INC_KEY.get(name,'Web_news' if web else 'OTT_free')}), CPM-tier shift {t:+.2f}, language adjustment, shrunk toward baseline", "confidence": "Low"}})
    p = {k: v / 10 for k, v in zip(AGES, a10)}; ginfo = out[-1]["gender"]["value"]["pct"]
    aff = []
    if "Sports" in cats: aff.append("Cricket fans")
    if "Entertainment" in cats: aff.append("Movie buffs")
    if "News" in cats: aff.append("News followers")
    if "Finance" in cats: aff += ["Investors", "Young professionals"]
    if "Education" in cats: aff.append("Students")
    if "Regional" in cats: aff.append("Regional culture fans")
    if "Music" in cats: aff.append("Music lovers")
    if p["25-34"] >= 33 and "Young professionals" not in aff: aff.append("Young professionals")
    if p["35-44"] >= 24 and ginfo["female"] >= 40: aff.append("Young parents")
    if ginfo["male"] >= 62 and (i10[0]+i10[1]) >= 330: aff.append("Auto intenders")
    if p["18-24"] >= 24 and "Students" not in aff: aff.append("Students")
    out[-1]["affinities"] = {"value": aff[:4], "status": "Estimated", "method": "Rules from category and audience mix (e.g. Young parents: 35-44 >= 24% and female >= 40%)", "confidence": "Low"}

# validation
for o in out:
    for k, n in (("gender", 3), ("age", 5), ("income", 5)):
        v = o[k]["value"]; assert abs(sum(v["pct"].values()) - 100) < 1e-6 and sum(v["counts"].values()) == o["mau_used"], (o["name"], k)
    assert o["mau_used"] > 0 and o["affinities"]["value"]
vec = {o["name"]: [*o["gender"]["value"]["pct"].values(), *o["age"]["value"]["pct"].values(), *o["income"]["value"]["pct"].values()] for o in out}
d = min((sum(abs(a - b) for a, b in zip(vec[x], vec[y])), x, y) for x, y in itertools.combinations(vec, 2))
assert len({tuple(v) for v in vec.values()}) == len(vec) and d[0] >= 3, d
json.dump(out, open("data/properties_step4.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
with open("data/properties_step4.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh); w.writerow(["property_id","name","mau_used","female_pct","male_pct","unknown_pct"] + AGES + INC + ["affinities"])
    for o in out:
        g = o["gender"]["value"]["pct"]; w.writerow([o["property_id"], o["name"], o["mau_used"], g["female"], g["male"], g["unknown"],
            *o["age"]["value"]["pct"].values(), *o["income"]["value"]["pct"].values(), "; ".join(o["affinities"]["value"])])
print(len(out), "properties; all splits sum to 100 and counts sum to MAU; no identical splits")
print("closest pairs (sum of absolute differences, % points):", [(round(x, 1), a, b) for x, a, b in sorted((sum(abs(p - q) for p, q in zip(vec[a], vec[b])), a, b) for a, b in itertools.combinations(vec, 2))[:4]])
for n in ("JioHotstar", "Cricbuzz", "Moneycontrol", "DramaBox"):
    o = next(x for x in out if x["name"] == n); print(n, o["gender"]["value"]["pct"], list(o["age"]["value"]["pct"].values()), list(o["income"]["value"]["pct"].values()), o["affinities"]["value"])
