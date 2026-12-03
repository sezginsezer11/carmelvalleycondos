#!/usr/bin/env python3
"""Write data/map.json for the neighborhood map (assets/cv-map.js, a port of the pacifichighlandsranchhomes.com map).

    python3 tools/build_map_data.py      (build.py runs it)

Sources
- ~/content-brain/communities/*.json   boundaries (Sez's Google My Maps), year built, builder, assigned elementary
- ~/content-brain/schools, places       school, park and shopping pins
- ~/content-brain/market/<slug>-ttm.json  last-12-months sales (sold-listings feed)
- ~/content-brain/fees/latest.json      median monthly HOA (pull_fees.py)
- tools/hub_communities.json            which communities appear, their pages and carmelvalley.com links
- content-brain type, else tools/atlas_home_types.json + hub "types"  condo / townhome / detached
- community-atlas DATA                  home counts (California Title Company community chart)
A fact listed in a record's unverified_fields is left off the map.
"""
import glob
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRAIN = os.path.expanduser("~/content-brain")
OUT = os.path.join(ROOT, "data", "map.json")
TYPE = {"condo": "condo", "town": "town", "detached": "sfr"}   # sfr = detached homes (incl. detached condos: single-family homes, condo on title)
BTYPE = {"condo": "condo", "townhome": "town", "single-family": "sfr"}


def unverified(rec, field):
    return any(str(u).split(" --")[0].strip().startswith(field) for u in rec.get("unverified_fields", []))


def rings_of(b):
    b = json.loads(b) if isinstance(b, str) else b
    if not b:
        return []
    if isinstance(b[0][0], (int, float)):
        b = [b]
    return [[[round(p[0], 6), round(p[1], 6)] for p in r] for r in b]


def main():
    hub = json.load(open(os.path.join(ROOT, "tools", "hub_communities.json"), encoding="utf-8"))
    types = json.load(open(os.path.join(ROOT, "tools", "atlas_home_types.json"), encoding="utf-8"))
    types.update({k: v for k, v in hub.get("types", {}).items() if not k.startswith("_")})
    atlas = open(os.path.join(ROOT, "community-atlas", "index.html"), encoding="utf-8").read()
    homes = {c["n"]: c.get("homes") for c in json.loads(re.search(r"var DATA=(\{.*?\});\n", atlas, re.S).group(1))["c"]}
    recs = {}
    for f in glob.glob(os.path.join(BRAIN, "communities", "*.json")):
        r = json.load(open(f, encoding="utf-8"))
        recs[r["name"].lower()] = r
    schools = {os.path.basename(f)[:-5]: json.load(open(f, encoding="utf-8")) for f in glob.glob(os.path.join(BRAIN, "schools", "*.json"))}
    fees = {c["name"].lower(): c for c in json.load(open(os.path.join(BRAIN, "fees", "latest.json"), encoding="utf-8"))["communities"]}
    fees_date = json.load(open(os.path.join(BRAIN, "fees", "latest.json"), encoding="utf-8")).get("_pulled", "")

    comms, cards, used_schools = [], {}, set()
    for n in hub["communities"]:
        r = recs.get(n.lower())
        if not r or not r.get("boundary"):
            raise SystemExit(f"{n}: no content-brain record with a boundary")
        # content-brain type first; "mixed" communities fall back to this site's own list
        t = BTYPE.get(r.get("type")) or TYPE.get(types.get(n), "town")
        if types.get(n) == "detached":
            t = "sfr"
        c = {"name": n, "type": t, "rings": rings_of(r["boundary"])}
        if r.get("geo"):
            c["center"] = [r["geo"]["lat"], r["geo"]["lng"]]
        b = r.get("built") or {}
        if b.get("from") and not unverified(r, "built"):
            c["years"] = str(b["from"]) if b["from"] == b.get("to") or not b.get("to") else f'{b["from"]}–{b["to"]}'
        if r.get("builder") and not unverified(r, "builder"):
            c["builder"] = r["builder"]
        h = homes.get(n)
        if h and str(h).isdigit():
            c["homes"] = int(h)
        if r.get("gated") is True and not unverified(r, "gated"):
            c["gated"] = True
        el = [s for s in (r.get("schools") or {}).get("elementary", []) if s.get("attendance_area")]
        if el and el[0]["slug"] in schools:
            c["elementary"] = schools[el[0]["slug"]]["name"]
        for lvl in ("elementary", "middle", "high"):
            for s in (r.get("schools") or {}).get(lvl, []):
                if s.get("attendance_area") and s["slug"] in schools:
                    used_schools.add(s["slug"])
        if n in hub.get("pages", {}):
            c["url"], c["own"] = hub["pages"][n], True
        elif n in hub.get("ext", {}):
            c["url"] = hub["ext"][n]
        comms.append(c)

        card = {}
        ttm = os.path.join(BRAIN, "market", f'{r["slug"]}-ttm.json')
        if os.path.exists(ttm):
            m = json.load(open(ttm, encoding="utf-8"))
            if m.get("sales_count"):
                card["ttm"] = [m["sales_count"], m["median_price"], m["price_range"][0], m["price_range"][1]]
                card["ttm_end"] = m["period_end"]
        fe = fees.get(n.lower()) or fees.get(r.get("api_community", "").lower())
        if fe and fe.get("median_hoa_monthly") and fe.get("hoa_properties_reporting", 0) >= 3:
            card["hoa"] = round(fe["median_hoa_monthly"])
        if card:
            cards[n] = card

    pts = [p for c in comms for r in c["rings"] for p in r]
    lat0, lat1 = min(p[0] for p in pts) - .006, max(p[0] for p in pts) + .006
    lng0, lng1 = min(p[1] for p in pts) - .006, max(p[1] for p in pts) + .006
    inside = lambda g: g and lat0 <= g["lat"] <= lat1 and lng0 <= g["lng"] <= lng1
    places = []
    for f in sorted(glob.glob(os.path.join(BRAIN, "places", "*.json"))):
        p = json.load(open(f, encoding="utf-8"))
        if p.get("category") in ("park", "shopping") and inside(p.get("geo")):
            places.append({"name": p["name"], "lat": p["geo"]["lat"], "lng": p["geo"]["lng"], "kind": p["category"]})
    pins = [{"name": schools[s]["name"], "district": schools[s].get("district", ""), "grades": schools[s].get("grades", ""),
             "lat": schools[s]["geo"]["lat"], "lng": schools[s]["geo"]["lng"], "level": schools[s].get("level", "")}
            for s in sorted(used_schools) if schools[s].get("geo")]
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump({"area": "Carmel Valley", "fees_pulled": fees_date, "schools": pins, "places": places,
               "communities": comms, "cards": cards},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(f"wrote data/map.json: {len(comms)} communities, {len(cards)} cards, {len(pins)} schools, {len(places)} places, "
          f"{os.path.getsize(OUT) // 1024} KB")


if __name__ == "__main__":
    main()
