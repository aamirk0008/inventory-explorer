"""Step 1: parse, merge variants, flag CPM outliers, classify India status.
Run from the project root: python3 scripts/step1_clean.py
Outputs: data/properties_base.csv, data/row_map.csv"""
import csv, statistics as st
from collections import defaultdict

RAW = "data/raw/SpendOptix_inventory_sample.csv"
ENV = {"OTT": "OTT", "CTV": "CTV", "Web": "Web/mWeb", "App": "App"}
ALIAS = {  # raw name -> canonical property
 "Hindi News:Aaj Tak Live TV App": "Aaj Tak", "aajtak.in": "Aaj Tak",
 "ZEE5: Movies, TV Shows, Series": "ZEE5", "JioTV+: LiveTV & OTTs": "JioTV+", "Jiotv+": "JioTV+",
 "DramaBox - Stream Drama Shorts": "DramaBox", "Viki: Asian Dramas & Movies": "Viki",
 "Sun NXT - Live TV & Movies": "Sun NXT", "Plex: Find Movies & TV Shows": "Plex",
 "Soda Reels - Drama & show": "Soda Reels", "Fun Drama - Watch Short Dramas": "Fun Drama",
 "Coolita Channel": "Coolita", "Browser TV Web - BrowseHere": "BrowseHere",
 "TCL CHANNEL": "TCL Channel", "Xiaomi TV+: Watch Live TV": "Xiaomi TV+",
 "SAMSUNG TV PLUS": "Samsung TV Plus", "MovieArk: Stream Movies & Live": "MovieArk",
 "moneycontrol.com": "Moneycontrol", "newsbytesapp.com": "NewsBytes", "cricbuzz.com": "Cricbuzz",
 "navbharattimes.indiatimes.com": "Navbharat Times", "learncbse.in": "LearnCBSE",
 "hindustantimes.com": "Hindustan Times", "livehindustan.com": "Live Hindustan",
 "jagran.com": "Jagran", "eenadu.net": "Eenadu",
}
# status: India = Indian brand or India-specific service; Global = global service sold in India, not India-focused;
# Unverified = no public evidence of India focus found. Default UI hides Global and Unverified (toggle).
S = {"India":"India","Global":"Global","Unv":"Unverified"}
INDIA = {
 "JioHotstar":("India","High","Indian streaming brand"), "ZEE5":("India","High","Indian streaming brand"),
 "Aaj Tak":("India","High","Indian news brand (TV Today Network)"), "JioTV+":("India","High","Jio Platforms; Indian app"),
 "Sun NXT":("India","High","Sun Network, Indian OTT"), "Jio Setup Box":("India","High","Jio Platforms hardware"),
 "Xiaomi TV+":("India","Medium","Xiaomi TV+ runs on Xiaomi TVs sold in India; India-specific channel lineup not checked"),
 "Coolita":("India","Medium","FAST on Coolita OS TVs from Croma, Thomson, Panasonic, Lloyd, Itel; 2M+ devices shipped in India (indiantelevision.com, digitaltveurope.com, Oct 2023)"),
 "Samsung TV Plus":("India","High","Launched in India Mar 2021; 180+ channels, 14 languages (news.samsung.com/in, Apr 2026)"),
 "Moneycontrol":("India","High","Indian finance site"), "NewsBytes":("India","High","Indian news app and site"),
 "Cricbuzz":("India","High","Indian cricket site"), "Navbharat Times":("India","High","Times Group Hindi news"),
 "LearnCBSE":("India","High","Indian CBSE education site"), "Hindustan Times":("India","High","Indian English news"),
 "Live Hindustan":("India","High","Indian Hindi news"), "Jagran":("India","High","Indian Hindi news"),
 "Eenadu":("India","High","Indian Telugu news"),
 "Plex":("Global","High","US-based global service; India MAU of 0.2M suggests marginal use"),
 "Viki":("Global","High","Rakuten Viki, Singapore; Asian-drama focus, global audience"),
 "DramaBox":("Global","Low","Short-drama app; publisher and India focus not verified"),
 "TCL Channel":("Global","Medium","TCL's global FAST service; TCL sells TVs in India but no India-specific channel evidence found"),
 "Soda Reels":("Unverified","Low","No public India evidence found"), "Fun Drama":("Unverified","Low","No public India evidence found"),
 "MovieArk":("Unverified","Low","Developer FALCON GLOBAL TECH; no India evidence found"),
 "BrowseHere":("Unverified","Low","No public information found"),
}
def num(s): return int(s.replace(",", "").strip())
rows = []
for i, r in enumerate(csv.DictReader(open(RAW, encoding="utf-8-sig")), 1):
    rows.append({"row": i, "raw_name": r["property_name"], "type": r["type"], "cpm": float(r["cpm_inr"]),
                 "mau": num(r["monthly_users"]), "prop": ALIAS.get(r["property_name"], r["property_name"])})

# CPM outliers per type: modified z-score on median/MAD, threshold 2.5.
# If MAD = 0, flag values more than 25% from the median. Outliers are capped at the fence.
lim = {}
for t in {r["type"] for r in rows}:
    v = [r["cpm"] for r in rows if r["type"] == t]
    med = st.median(v); mad = st.median([abs(x - med) for x in v])
    cap = med + 2.5 * mad / 0.6745 if mad else med * 1.25
    lim[t] = (med, mad, cap)
for r in rows:
    med, mad, cap = lim[r["type"]]
    r["flag"] = r["cpm"] > cap
    r["cpm_adj"] = round(cap) if r["flag"] else r["cpm"]

groups = defaultdict(list)
for r in rows: groups[r["prop"]].append(r)
out, rmap = [], []
for k, (name, g) in enumerate(groups.items(), 1):
    w = sum(x["mau"] for x in g)
    mau = max(x["mau"] for x in g)               # lower bound of the union of overlapping users
    cpm0 = round(sum(x["cpm"] * x["mau"] for x in g) / w)
    cpm1 = round(sum(x["cpm_adj"] * x["mau"] for x in g) / w)
    st_, conf, ev = INDIA[name]
    notes = []
    if any(x["flag"] for x in g):
        t = g[0]["type"]; notes.append(f"CPM outlier vs {t} median {lim[t][0]:.0f}; capped at {lim[t][2]:.0f}")
    if len(g) > 1: notes.append("merged " + " + ".join(f'{x["raw_name"]} ({x["type"]}, {x["mau"]:,})' for x in g))
    if name == "Coolita": notes.append("MAU equals devices shipped; likely overstated")
    if name in ("Xiaomi TV+", "MovieArk"): notes.append("Unusually precise user count; verify")
    if name == "Jio Setup Box": notes.append("May overlap JioTV+; kept separate (hardware)")
    pid = f"P{k:02d}"
    out.append({"property_id": pid, "name": name, "environments": "; ".join(dict.fromkeys(ENV[x["type"]] for x in g)),
        "mau_used": mau, "mau_basis": "max of merged rows" if len(g) > 1 else "as given",
        "cpm_original": cpm0, "cpm_used": cpm1, "cpm_flag": "outlier" if any(x["flag"] for x in g) else "ok",
        "india_status": st_, "india_confidence": conf, "india_evidence": ev,
        "source_rows": "; ".join(str(x["row"]) for x in g), "notes": " | ".join(notes)})
    for x in g:
        rmap.append({"row": x["row"], "raw_name": x["raw_name"], "type": x["type"], "mau": x["mau"], "cpm": x["cpm"],
                     "property_id": pid, "property": name, "action": "merged" if len(g) > 1 else "kept"})
for f, data in (("data/properties_base.csv", out), ("data/row_map.csv", rmap)):
    w = csv.DictWriter(open(f, "w", newline="", encoding="utf-8"), fieldnames=data[0].keys()); w.writeheader(); w.writerows(data)
print(len(rows), "raw rows ->", len(out), "properties")
print({k: (round(v[0]), round(v[1]), round(v[2])) for k, v in lim.items()})
print("outliers:", [(r["raw_name"], r["cpm"], r["cpm_adj"]) for r in rows if r["flag"]])
from collections import Counter; print(Counter(o["india_status"] for o in out))
