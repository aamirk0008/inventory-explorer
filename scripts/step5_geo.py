"""Step 5: Top-8-metro share, per-metro split and state allocation for each property.
metro_share = 0.12 + 0.55 x (Premium + Upper-Middle share), x1.15 for English-only, x0.80 for Hindi-only, clamped to 0.06-0.60.
Per-metro split = base metro weights x language fit (union of the language shares of each metro).
State allocation = state internet-user share x language fit, normalised so states sum to the property's MAU.
All values are estimates (confidence Low). Run: python3 scripts/step5_geo.py"""
import json
METROS = ["Mumbai","Delhi","Bengaluru","Hyderabad","Chennai","Pune","Kolkata","Ahmedabad"]
BASE = [17,22,14,9,9,7,14,8]
LG = ["Hindi","English","Tamil","Telugu","Kannada","Malayalam","Bengali","Marathi","Gujarati","Punjabi","Odia"]
def row(*v): return dict(zip(LG, v))
M = {  # share of metro internet users who use each language (can overlap; estimates)
 "Mumbai":    row(.45,.30,.03,.02,.02,.03,.02,.35,.20,.02,.01),
 "Delhi":     row(.65,.30,.02,.01,.01,.02,.03,.01,.02,.20,.01),
 "Bengaluru": row(.25,.35,.15,.15,.45,.08,.02,.03,.02,.01,.01),
 "Hyderabad": row(.30,.30,.03,.60,.03,.02,.01,.04,.02,.01,.01),
 "Chennai":   row(.10,.30,.75,.15,.02,.05,.01,.01,.02,.01,.01),
 "Pune":      row(.40,.30,.02,.02,.03,.02,.01,.65,.05,.02,.01),
 "Kolkata":   row(.40,.25,.01,.01,.01,.01,.75,.01,.03,.01,.03),
 "Ahmedabad": row(.35,.20,.01,.01,.01,.01,.01,.02,.85,.01,.01)}
STATES = {  # (share of India internet users %, language shares)  rough estimates
 "Uttar Pradesh": (12.5, {"Hindi":.90,"English":.12,"Punjabi":.01,"Bengali":.005}),
 "Maharashtra": (9.5, {"Marathi":.70,"Hindi":.35,"English":.20,"Gujarati":.05,"Telugu":.02,"Kannada":.03}),
 "Bihar": (5.5, {"Hindi":.85,"English":.08}),
 "West Bengal": (6.0, {"Bengali":.85,"Hindi":.30,"English":.15}),
 "Tamil Nadu": (6.0, {"Tamil":.90,"English":.20,"Telugu":.06,"Malayalam":.02,"Kannada":.02,"Hindi":.05}),
 "Karnataka": (5.0, {"Kannada":.65,"English":.25,"Telugu":.10,"Tamil":.08,"Hindi":.15,"Malayalam":.03,"Marathi":.03}),
 "Gujarat": (5.0, {"Gujarati":.88,"Hindi":.35,"English":.12}),
 "Rajasthan": (5.0, {"Hindi":.90,"English":.08,"Punjabi":.02}),
 "Madhya Pradesh": (5.0, {"Hindi":.92,"English":.08,"Marathi":.03}),
 "Andhra Pradesh": (4.5, {"Telugu":.88,"English":.12,"Hindi":.10,"Tamil":.02,"Kannada":.01}),
 "Telangana": (3.5, {"Telugu":.70,"English":.20,"Hindi":.25,"Kannada":.03,"Marathi":.04}),
 "Kerala": (3.5, {"Malayalam":.92,"English":.25,"Hindi":.08,"Tamil":.03}),
 "Delhi": (3.0, {"Hindi":.80,"English":.35,"Punjabi":.18,"Bengali":.03}),
 "Punjab": (2.0, {"Punjabi":.85,"Hindi":.45,"English":.15}),
 "Odisha": (2.0, {"Odia":.85,"Hindi":.30,"English":.10,"Bengali":.03}),
 "Other states": (22.0, {"Hindi":.55,"English":.15,"Bengali":.05,"Odia":.05,"Punjabi":.05,"Marathi":.03,"Gujarati":.03,"Kannada":.02,"Tamil":.02,"Telugu":.02,"Malayalam":.02})}
def fit(shares, langs):
    p = 1.0
    for l in langs: p *= 1 - shares.get(l, 0)
    return 1 - p
def lrm(vals, total):
    s = sum(vals); raw = [v * total / s for v in vals]; fl = [int(x) for x in raw]
    for i in sorted(range(len(raw)), key=lambda i: raw[i] - fl[i], reverse=True)[:total - sum(fl)]: fl[i] += 1
    return fl

out = json.load(open("data/properties_step4.json", encoding="utf-8"))
for o in out:
    langs = o["languages"]["value"]; mau = o["mau_used"]; inc = o["income"]["value"]["pct"]
    rich = (inc["Premium"] + inc["Upper-Middle"]) / 100
    mult = 1.15 if langs == ["English"] else 0.80 if langs == ["Hindi"] else 1.0
    share = round(max(0.06, min(0.60, (0.12 + 0.55 * rich) * mult)), 3)
    w = [b * fit(M[m], langs) for b, m in zip(BASE, METROS)]
    pct = lrm(w, 1000); mreach = round(mau * share)
    o["metro_share"] = {"value": share, "status": "Estimated", "confidence": "Low",
        "method": f"Affluence-based metro share (Premium + Upper-Middle = {rich:.0%}) with language factor x{mult}; no first-party location data"}
    o["metro_split"] = {"value": {"pct": dict(zip(METROS, [x / 10 for x in pct])), "counts": dict(zip(METROS, lrm(pct, mreach)))},
        "status": "Estimated", "confidence": "Low", "method": "Metro population weights x share of each metro's users who use the property's languages"}
    sw = [s * fit(l, langs) for s, l in STATES.values()]; sp = lrm(sw, 1000)
    o["state_split"] = {"value": {"pct": dict(zip(STATES, [x / 10 for x in sp])), "counts": dict(zip(STATES, lrm(sp, mau)))},
        "status": "Estimated", "confidence": "Low", "method": "State internet-user share x language fit, normalised to the property's MAU"}
for o in out:
    ms = o["metro_split"]["value"]
    assert abs(sum(ms["pct"].values()) - 100) < 1e-6 and sum(ms["counts"].values()) == round(o["mau_used"] * o["metro_share"]["value"])
    assert abs(sum(o["state_split"]["value"]["pct"].values()) - 100) < 1e-6 and sum(o["state_split"]["value"]["counts"].values()) == o["mau_used"]
    assert 0.06 <= o["metro_share"]["value"] <= 0.60 and sum(ms["counts"].values()) > 0
json.dump(out, open("data/properties_final.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(out), "properties; metro and state splits validated")
for n in ("JioHotstar","Eenadu","Jagran","Moneycontrol","Cricbuzz"):
    o = next(x for x in out if x["name"] == n)
    print(f'{n}: metro share {o["metro_share"]["value"]:.1%}; top metros', sorted(o["metro_split"]["value"]["pct"].items(), key=lambda kv: -kv[1])[:3], '; UP', o["state_split"]["value"]["pct"]["Uttar Pradesh"], '%')
