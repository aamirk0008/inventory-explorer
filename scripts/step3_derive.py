"""Step 3: derive platform, media type, environment, geography, category, languages and floor CPM.
Every derived value is stored as {value, status, method, confidence}. Run: python3 scripts/step3_derive.py"""
import csv, json

LANGS = ["Hindi","English","Tamil","Telugu","Kannada","Malayalam","Bengali","Marathi","Gujarati","Punjabi","Odia"]
CATS = ["Sports","News","Kids","Entertainment","Music","Regional","Finance","Lifestyle","Gaming","Education","Shopping","Utilities"]
PLAT = ["Android","iOS","Web","CTV/Smart TV"]
A, I, W, T = "Android", "iOS", "Web", "CTV/Smart TV"
ALL = LANGS
SOUTH = ["Tamil","Telugu","Kannada","Malayalam"]
def f(value, status, method, conf): return {"value": value, "status": status, "method": method, "confidence": conf}

# name: (platforms, categories, languages, geography)  each as (value, status, method, confidence)
SPEC = {
 "JioHotstar": (f([A,I,W,T],"Known","JioStar launch release (mobile + Connected TV) and JioHotstar FAQ (website login)","High"),
   f(["Entertainment","Sports"],"Estimated","Brand: general entertainment plus live cricket","High"),
   f(["Hindi","English","Tamil","Telugu","Kannada","Malayalam","Bengali","Marathi","Gujarati","Punjabi"],"Known","JioHotstar FAQ language list; Punjabi from IPL 2026 coverage plan; Odia not listed","High"), None),
 "ZEE5": (f([A,I,W,T],"Estimated","Multi-platform OTT convention (apps, web, smart TV)","Medium"),
   f(["Entertainment","Regional"],"Estimated","Brand: general entertainment with strong regional catalogue","Medium"),
   f(ALL,"Estimated","ZEE5 is marketed in 12 languages; mapped to the fixed 11-language list (Bhojpuri not in list)","Medium"), None),
 "Aaj Tak": (f([A,I,W],"Estimated","News app on both stores plus aajtak.in","High"),
   f(["News"],"Estimated","Publisher brand: Hindi news channel","High"),
   f(["Hindi"],"Known","App Store listing 'Hindi News by Aaj Tak'; aajtak.in is the Hindi site","High"), None),
 "JioTV+": (f([A,I,T],"Estimated","Telecom OTT aggregator: mobile apps plus TV/STB","Medium"),
   f(["Entertainment","News","Sports"],"Estimated","Aggregates live TV across genres and OTT apps","Medium"),
   f(ALL,"Known","App Store listing: 16+ languages; mapped to the fixed list","High"), None),
 "Sun NXT": (f([A,I,W,T],"Estimated","Multi-platform OTT convention","Medium"),
   f(["Entertainment","Regional"],"Estimated","South Indian regional entertainment","High"),
   f(["Tamil","Malayalam","Telugu","Kannada","Marathi"],"Known","Languages listed in Airtel Xstream partner description (Sept 2025)","Medium"),
   f(["Tamil Nadu","Kerala","Andhra Pradesh","Telangana","Karnataka","Maharashtra"],"Estimated","States where the catalogue's languages are official","Medium")),
 "Coolita": (f([T],"Known","Smart-TV operating system (Croma, Thomson, Panasonic, Lloyd, Itel)","High"),
   f(["Entertainment"],"Estimated","FAST channel bundle; lineup not itemised","Low"),
   f(["Hindi","English"],"Estimated","Q Play+ channels (The Q, Sadhguru TV, BH Live) are Hindi and English","Low"), None),
 "Samsung TV Plus": (f([T],"Known","Pre-installed on Samsung Smart TVs","High"),
   f(["Entertainment","News","Music"],"Estimated","FAST lineup includes Aaj Tak HD, India TV and B4U Music","Medium"),
   f(["Hindi","English","Tamil","Telugu","Kannada","Malayalam","Bengali","Marathi"],"Estimated","Samsung states 14 languages across 180+ channels; list not published, so the main Indian languages are assumed","Low"), None),
 "Xiaomi TV+": (f([T],"Estimated","Runs on Xiaomi smart TVs","Medium"),
   f(["Entertainment"],"Estimated","FAST/live TV aggregator","Medium"),
   f(["Hindi","English"],"Estimated","Default for national FAST services with no language disclosure","Low"), None),
 "Jio Setup Box": (f([T],"Estimated","Set-top box hardware","High"),
   f(["Entertainment","News","Sports"],"Estimated","Jio ecosystem bundles live TV, news and sports","Medium"),
   f(ALL,"Estimated","Jio TV ecosystem carries 16+ languages (JioTV listing); assumed for the box","Medium"), None),
 "Moneycontrol": (f([W],"Estimated","Website row","High"), f(["Finance","News"],"Estimated","Markets and business news site","High"),
   f(["English"],"Estimated","English-language site; Hindi edition is a separate domain","Medium"), None),
 "NewsBytes": (f([W],"Estimated","Website row","High"), f(["News"],"Estimated","Short-news publisher","High"),
   f(["English","Hindi"],"Estimated","Site and app publish in English and Hindi","Medium"), None),
 "Cricbuzz": (f([W],"Estimated","Website row","High"), f(["Sports"],"Estimated","Cricket scores and news","High"),
   f(["English","Hindi"],"Estimated","English and Hindi editions","Medium"), None),
 "Navbharat Times": (f([W],"Estimated","Website row","High"), f(["News"],"Estimated","Times Group Hindi newspaper","High"),
   f(["Hindi"],"Estimated","Hindi newspaper","High"), None),
 "LearnCBSE": (f([W],"Estimated","Website row","High"), f(["Education"],"Estimated","CBSE study material","High"),
   f(["English","Hindi"],"Estimated","English material with Hindi-medium solutions","Low"), None),
 "Hindustan Times": (f([W],"Estimated","Website row","High"), f(["News"],"Estimated","English national newspaper","High"),
   f(["English"],"Estimated","English newspaper","High"), None),
 "Live Hindustan": (f([W],"Estimated","Website row","High"), f(["News"],"Estimated","Hindi newspaper site (HT Media)","High"),
   f(["Hindi"],"Estimated","Hindi newspaper","High"), None),
 "Jagran": (f([W],"Estimated","Website row","High"), f(["News"],"Estimated","Hindi newspaper","High"),
   f(["Hindi"],"Estimated","Hindi newspaper","High"), None),
 "Eenadu": (f([W],"Estimated","Website row","High"), f(["News","Regional"],"Estimated","Telugu newspaper","High"),
   f(["Telugu"],"Estimated","Telugu newspaper","High"), f(["Andhra Pradesh","Telangana"],"Estimated","Telugu-speaking states","High")),
 # Hidden by default (Global / Unverified): low confidence throughout
 "DramaBox": (f([A,I],"Estimated","Mobile-only short-drama app","Medium"), f(["Entertainment"],"Estimated","Short dramas","High"),
   f(["Hindi","English"],"Estimated","Assumed Hindi and English for India","Low"), None),
 "Viki": (f([A,I,W,T],"Estimated","Multi-platform OTT convention","Medium"), f(["Entertainment"],"Estimated","Asian dramas","High"),
   f(["English"],"Estimated","English interface and subtitles","Low"), None),
 "Plex": (f([A,I,W,T],"Estimated","Multi-platform OTT convention","Medium"), f(["Entertainment"],"Estimated","Free movies and TV","High"),
   f(["English"],"Estimated","Mostly English catalogue","Medium"), None),
 "Soda Reels": (f([A,I],"Estimated","Mobile-only short-drama app","Low"), f(["Entertainment"],"Estimated","Short dramas","Medium"),
   f(["Hindi","English"],"Estimated","Assumed Hindi and English for India","Low"), None),
 "Fun Drama": (f([A,I],"Estimated","Mobile-only short-drama app","Low"), f(["Entertainment"],"Estimated","Short dramas","Medium"),
   f(["English","Hindi"],"Estimated","Assumed English and Hindi","Low"), None),
 "BrowseHere": (f([T,W],"Estimated","Name suggests browser on TV","Low"), f(["Utilities"],"Estimated","Browser product","Low"),
   f(["English"],"Estimated","No language information","Low"), None),
 "TCL Channel": (f([T],"Known","Pre-installed streaming channel on TCL TVs","High"), f(["Entertainment"],"Estimated","FAST bundle","Medium"),
   f(["English","Hindi"],"Estimated","Assumed English and Hindi for India","Low"), None),
 "MovieArk": (f([A,T],"Estimated","Android app listing","Low"), f(["Entertainment"],"Estimated","Free movies","Medium"),
   f(["English","Hindi"],"Estimated","Assumed English and Hindi","Low"), None),
}
ENVMAP = {"OTT": ["App","OTT"], "CTV": ["CTV"], "Web/mWeb": ["Web/mWeb"]}
out = []
for r in csv.DictReader(open("data/properties_base.csv", encoding="utf-8")):
    plat, cat, lang, geo = SPEC[r["name"]]
    envs = [e.strip() for e in r["environments"].split(";")]
    env = list(dict.fromkeys(x for e in envs for x in ENVMAP[e]))
    media = ["Video"] if any(e in envs for e in ("OTT","CTV")) else []
    if "Web/mWeb" in envs: media.append("Display")
    cpm0, cpm1 = float(r["cpm_original"]), float(r["cpm_used"])
    floor = min(int(round(0.75 * cpm1 / 5) * 5), int(cpm0), int(cpm1))
    out.append({**r, "mau_used": int(r["mau_used"]), "cpm_original": int(cpm0), "cpm_used": int(cpm1),
        "platform": plat,
        "media_type": f(media, "Estimated", "Rule: OTT and CTV inventory is video; web inventory is display", "Medium"),
        "environment": f(env, "Known", "Mapped from the input type (OTT = App + OTT)", "High"),
        "geography": geo or f(["National"], "Estimated", "Input MAU is India-wide; no state skew evidence found", "Medium"),
        "category": cat, "languages": lang,
        "floor_cpm": f(floor, "Estimated", "75% of CPM used, rounded to ₹5; never above the given CPM", "Medium")})
# validation
for o in out:
    assert set(o["languages"]["value"]) <= set(LANGS) and o["languages"]["value"], o["name"]
    assert set(o["category"]["value"]) <= set(CATS) and set(o["platform"]["value"]) <= set(PLAT), o["name"]
    assert 0 < o["floor_cpm"]["value"] <= o["cpm_original"], o["name"]
    for k in ("platform","media_type","environment","geography","category","languages","floor_cpm"):
        assert set(o[k]) == {"value","status","method","confidence"}, (o["name"], k)
json.dump(out, open("data/properties_step3.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
with open("data/properties_step3.csv","w",newline="",encoding="utf-8") as fh:
    cols = ["property_id","name","india_status","mau_used","cpm_used","floor_cpm","environment","platform","media_type","category","languages","geography"]
    w = csv.writer(fh); w.writerow(cols + ["languages_status","languages_confidence"])
    for o in out:
        row = [o["property_id"],o["name"],o["india_status"],o["mau_used"],o["cpm_used"]]
        for k in cols[5:]:
            v = o[k]["value"]; row.append(v if isinstance(v,int) else "; ".join(v))
        w.writerow(row + [o["languages"]["status"], o["languages"]["confidence"]])
print(len(out), "properties validated")
tl = [o["name"] for o in out if "Tamil" in o["languages"]["value"] or "Telugu" in o["languages"]["value"]]
print("Tamil/Telugu filter returns:", tl)
print("floor vs cpm:", [(o["name"], o["floor_cpm"]["value"], o["cpm_original"]) for o in out[:4]])
