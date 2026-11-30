#!/usr/bin/env python3
"""Build the home page: the directory of every Carmel Valley condo and townhome community.

    python3 tools/build_communities_hub.py

The SEO plan (~/seo-plan/plans/carmelvalleycondos.com.md, Option A, chosen 2026-11-23) makes the home page
a directory: title/H1/meta from the plan, map with an area list beside it (shared explorer), cards, how to choose, FAQ. The old
/carmel-valley-communities/ hub 301s here (see _redirects).

Inputs
- community-atlas/index.html   the DATA line (boundaries, areas, home counts) from tools/build_atlas.py
- tools/hub_communities.json   which communities appear (condos & townhomes), area text, links, photos
- tools/atlas_home_types.json  condo / townhome type per community
- tools/communities/*.json     verified year built, for communities with a guide
- tools/build.py                 the shared shell (head, header, hero, Sez contact section, footer)
Run tools/build_atlas.py first when the map changes, and tools/build_llm_files.py after. Stdlib only.
"""
import glob
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from explorer import explorer  # noqa: E402  (shared with carmelvalleyhomesforsale.com)
import build as shell  # noqa: E402  shared head, header, hero, contact section and footer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = "/"
OUT = os.path.join(ROOT, "index.html")
SITE = "https://www.carmelvalleycondos.com"
HERO = "/images/carmel-valley-condos-townhomes-san-diego.jpg"
COLORS = {"n": "#0d8f84", "s": "#1456e8", "cch": "#c27a0e", "phr": "#e0691c", "tdm": "#3f9a2a",
          "th": "#d0346f", "dmm": "#7a4ce0", "rp": "#64748b"}
SHORT = {"n": "North of Del Mar Hts Rd", "s": "South of Del Mar Hts Rd"}

e = html.escape


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def load():
    atlas = open(os.path.join(ROOT, "community-atlas", "index.html"), encoding="utf-8").read()
    data = json.loads(re.search(r"var DATA=(\{.*?\});\n", atlas, re.S).group(1))
    hub = json.load(open(os.path.join(ROOT, "tools", "hub_communities.json"), encoding="utf-8"))
    return data, hub


def verified_facts():
    """Year built from the community guides (MLS-verified). Other communities show a dash."""
    built = {}
    for f in glob.glob(os.path.join(ROOT, "tools", "communities", "*.json")):
        c = json.load(open(f, encoding="utf-8"))
        for fact in c.get("facts", []):
            if fact.get("icon") == "built":
                built[c["name"]] = html.unescape(fact["value"])
    return built


def main():
    data, hub = load()
    types = json.load(open(os.path.join(ROOT, "tools", "atlas_home_types.json"), encoding="utf-8"))
    built = verified_facts()
    by_name = {c["n"]: c for c in data["c"]}
    missing = [n for n in hub["communities"] if n not in by_name]
    if missing:
        raise SystemExit("Not on the map (check spelling in tools/hub_communities.json): " + ", ".join(missing))
    areas = [(k, l) for k, l in data["subs"]]
    comms = [by_name[n] for n in hub["communities"]]
    pages, ext, photos, atext = hub.get("pages", {}), hub.get("ext", {}), hub.get("photos", {}), hub.get("areas", {})
    groups = [(k, l, sorted((c for c in comms if c.get("sub") == k), key=lambda c: c["n"])) for k, l in areas]
    groups = [g for g in groups if g[2]]
    total_homes = sum(c.get("homes") or 0 for c in comms)
    homes_floor = f"{total_homes // 100 * 100:,}"  # some communities have no count, so show "5,700+"

    def link(c):
        return pages.get(c["n"]) or ext.get(c["n"])

    # ---------- area sections (static, crawlable) ----------
    sec = []
    for k, label, cs in groups:
        homes = sum(c.get("homes") or 0 for c in cs)
        cards = []
        for c in cs:
            u = link(c)
            ph = photos.get(c["n"])
            img = (f'<img src="{ph}" alt="{e(c["n"])} in Carmel Valley" loading="lazy" width="320" height="200" sizes="(max-width: 460px) 92vw, 260px">'
                   if ph else f'<div class="cc-ph" aria-hidden="true">{e(c["n"][:1])}</div>')
            dt = "Detached condos" if hub.get("types", {}).get(c["n"]) == "detached" else ""
            meta = " &middot; ".join(s for s in [f'{c["homes"]} homes' if c.get("homes") else "", dt] if s) or "Condos &amp; townhomes"
            cta = ""
            if c["n"] in pages:
                cta = '<span class="cc-cta">Community guide &rarr;</span>'
            elif u:
                cta = '<span class="cc-cta">See homes &rarr;</span>'
            inner = (f'{img}<div class="cc-body"><h4>{e(c["n"])}</h4><div class="cc-meta">{meta}</div>'
                     f'<button type="button" class="cc-map" data-n="{e(c["n"])}">Show on map</button>{cta}</div>')
            if u:
                cards.append(f'<li class="cc"><a class="cc-link" href="{u}"><span class="sr">{e(c["n"])}</span></a>{inner}</li>')
            else:
                cards.append(f'<li class="cc">{inner}</li>')
        sec.append(f'''<div class="area" id="cards-{slug(label)}" style="--ac:{COLORS.get(k, "#64748b")}">
    <div class="area-head">
      <h3><span class="dot" aria-hidden="true"></span>{e(label)}</h3>
      <div class="area-stats">{len(cs)} communit{"y" if len(cs) == 1 else "ies"}{f" &middot; {homes:,} homes" if homes else ""}</div>
    </div>
    <p class="area-text">{e(atext.get(k, ""))}</p>
    <ul class="cc-grid">
      {"".join(cards)}
    </ul>
</div>''')

    # ---------- map explorer (same as carmelvalleyhomesforsale.com): area list beside the map ----------
    # Map card buttons: "See homes" and "Community guide".
    #   our guide:            See homes -> guide#listings, Community guide -> guide#location
    #   carmelvalley.com page: See homes -> that page,     second button -> Ask about (contact)
    #   neither:              See homes -> live listings full screen (#expand-map), second -> Ask about
    tname = {"condo": "Condo", "town": "Townhome", "detached": "Detached condo (single-family home)"}
    types.update({k: v for k, v in hub.get("types", {}).items() if not k.startswith("_")})
    xcomms = []
    for c in comms:
        n = c["n"]
        x = dict(c)
        t = tname.get(types.get(n))
        x["note"] = " &middot; ".join(s for s in [t or "", f"built {e(built[n])}" if n in built else ""] if s)
        if n in pages:
            x["hu"], x["gu"] = pages[n] + "#listings", pages[n] + "#location"
        else:
            x["hu"] = ext.get(n) or "#expand-map"
            x["gu"], x["gl"] = "#contact", "Ask about " + n
        xcomms.append(x)
    xgroups = [(k, l, [x for x in xcomms if x["sub"] == k and x["n"] in {c["n"] for c in cs}]) for k, l, cs in groups]
    xgroups = [(k, l, sorted(cs, key=lambda c: c["n"])) for k, l, cs in xgroups]
    xp = explorer(xcomms, xgroups, COLORS, pages, {}, list_title="Communities by Area",
                  hint="Every condo and townhome community in Carmel Valley, grouped by area. Open an area to see its communities, their type and how many homes each has, then tap one to find it on the map.",
                  map_aria="Map of Carmel Valley condo and townhome communities",
                  map_note="Boundaries are approximate. Home counts are from the California Title Company community chart. Year built is shown only where verified from MLS records.", phone_snap=False)

    # ---------- FAQ ----------
    biggest = max(groups, key=lambda g: len(g[2]))
    n_big = len(biggest[2])
    largest = sorted((c for c in comms if c.get("homes")), key=lambda c: -c["homes"])[:3]
    faqs = [
        ("How many condo and townhome communities are in Carmel Valley?",
         f"This map shows {len(comms)} condo and townhome communities in Carmel Valley (San Diego, 92130), with more than "
         f"{homes_floor} homes between them. They are spread across {len(groups)} areas, and {n_big} of them are {biggest[1][0].lower() + biggest[1][1:]}."),
        ("Which part of Carmel Valley has the most condos?",
         f"{biggest[1]}. It has {n_big} of the {len(comms)} condo and townhome communities on this map, so it usually has the most listings "
         "and the widest range of sizes and prices."),
        ("What are the largest condo communities in Carmel Valley?",
         "By number of homes, the largest are " + ", ".join(f"{c['n']} ({c['homes']} homes)" for c in largest) +
         ". Bigger communities tend to have more sales each year, which makes prices easier to compare."),
        ("Are there newer condos and townhomes in Carmel Valley?",
         "Yes. Pacific Highlands Ranch, in the east of Carmel Valley, was built out from the 2000s onward, so its attached homes are newer. "
         "Many communities there carry a Mello-Roos tax on top of the HOA fee, so compare the full monthly cost."),
        ("Is there a list of every condo community in Carmel Valley?",
         f"Yes. The list beside the map on this page has all {len(comms)} condo and townhome communities in Carmel Valley, grouped by area, "
         "with their type and number of homes. Open an area, then tap a community to see it on the map."),
        ("How do I find out what is for sale in a specific community?",
         "Tap the community on the map, then See homes. Where we have a community guide, it shows live listings, recent sales, "
         "monthly dues and schools. For any other community, call or email Sez Sezer for current listings and recent sales."),
    ]
    faq_html = "\n".join(f'      <details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in faqs)

    # ---------- JSON-LD ----------
    ld = [
        {"@context": "https://schema.org", "@type": "WebSite", "name": "Carmel Valley Condos", "url": SITE + "/"},
        {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Every Condo and Townhome Community in Carmel Valley",
         "url": SITE + PATH, "isPartOf": {"@type": "WebSite", "url": SITE + "/"},
         "about": {"@type": "Place", "name": "Carmel Valley, San Diego, CA 92130"},
         "mainEntity": {"@type": "ItemList", "numberOfItems": len(comms), "itemListElement": [
             dict({"@type": "ListItem", "position": i + 1, "name": c["n"]},
                  **({"url": SITE + pages[c["n"]]} if c["n"] in pages else {}))
             for i, c in enumerate(c for _, _, cs in groups for c in cs)]}},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"}]},
        {"@context": "https://schema.org", "@type": "RealEstateAgent", "name": "Sez Sezer",
         "image": SITE + "/images/sez-sezer-carmel-valley-realtor.jpg", "url": SITE + "/", "mainEntityOfPage": SITE + "/",
         "telephone": "+1-858-436-6585", "email": "sez@carmelvalley.com", "priceRange": "$$$",
         "description": "Real estate agent with Keller Williams Realty (DRE #01988197) specializing in Carmel Valley condo and townhome communities in San Diego, with more than 11 years of local experience.",
         "address": {"@type": "PostalAddress", "streetAddress": "12750 High Bluff Drive", "addressLocality": "San Diego",
                     "addressRegion": "CA", "postalCode": "92130", "addressCountry": "US"},
         "areaServed": {"@type": "Place", "name": "Carmel Valley, San Diego, CA 92130"},
         "memberOf": {"@type": "Organization", "name": "Keller Williams Realty"},
         "sameAs": ["https://www.carmelvalley.com/", "https://www.carmelvalleyhomesforsale.com/",
                    "https://www.homesforsaleinranchosantafe.com/"]},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]},
    ]
    jsonld = "\n".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld)

    # ---------- page: shared shell from tools/build.py ----------
    title = "Carmel Valley Condo & Townhome Communities (Directory)"
    desc = "A directory of every condo and townhome community in Carmel Valley, San Diego, with home counts and links to each community guide."
    assert len(title) <= 60 and len(desc) <= 155, (len(title), len(desc))
    hero_key = "carmel-valley/arborlake/arborlake-carmel-valley-32.jpg"
    # PHR-style film: one line and one button per screen, photos of Carmel Valley condo communities only
    hero = shell.chapters([
        (hero_key, "Arborlake condos around the lake in Carmel Valley", "h1",
         "Every Condo and Townhome Community in Carmel Valley", "#map-section", "Explore the map"),
        ("carmel-valley/the-heights/the-heights-carmel-valley-08.jpg", "Palm-lined entry drive at The Heights in Carmel Valley", "h2",
         "Compare communities, area by area", "#communities", "Browse by area"),
        ("carmel-valley/arborlake/arborlake-carmel-valley-24.jpg", "The lake and condos at Arborlake in Carmel Valley", "h2",
         "Know what your condo is worth", "/home-value/", "Get your home&rsquo;s value"),
        ("carmel-valley/del-mar-villas/del-mar-villas-carmel-valley-17.jpg", "Del Mar Villas condo building in Carmel Valley", "h2",
         "Questions about a Carmel Valley condo? Ask Sez.", "#contact", "Talk to Sez"),
    ])
    # guide tiles: one big photo per community guide
    gt = []
    for f in sorted(glob.glob(os.path.join(ROOT, "tools", "communities", "*.json"))):
        c = json.load(open(f, encoding="utf-8"))
        fx = {x["icon"]: html.unescape(x["value"]) for x in c.get("facts", [])}
        kind = {"condo": "condos", "town": "townhomes"}.get(c.get("type"), "homes")
        line = " &middot; ".join(v for v in [f'{fx["units"]} {kind}' if "units" in fx else "", f'built {fx["built"]}' if "built" in fx else ""] if v)
        hp, alt = c["hero"].get("photo"), c["hero"].get("photo_alt", c["hero"]["alt"])
        if hp:
            img = shell.lib_img(hp, alt, sizes="(max-width: 600px) 80vw, (max-width: 900px) 50vw, 400px", widths=(640, 960, 1600))
        else:
            img = f'<img src="{c["hero"]["img"]}" alt="{e(alt)}" width="1275" height="840" loading="lazy" decoding="async" sizes="(max-width: 600px) 80vw, (max-width: 900px) 50vw, 400px">'
        gt.append((c["path"], e(c["name"]), line, img))
    guide_tiles = shell.tiles(gt)
    body = f'''{shell.sez_hello("Ask me anything about Carmel Valley condos and townhomes.")}
<section class="band"><div class="wrap">
<h2 class="center">Carmel Valley condo and townhome guides</h2>
{guide_tiles}
</div></section>
<section class="band intro-band"><div class="wrap narrow prose">
<p class="lead" data-speakable>Carmel Valley (San Diego, 92130) has {len(comms)} condo and townhome communities with more than {homes_floor} homes between them, spread across {len(groups)} areas. This directory shows each one on a map and in a list by area, with its type and number of homes, and links to a full guide where one exists.</p>
<p>For everything currently on the market, browse <a href="https://www.carmelvalley.com/condos-for-sale/">Carmel Valley condos for sale</a> or <a href="https://www.carmelvalley.com/townhomes-for-sale/">Carmel Valley townhomes for sale</a>.</p>
</div></section>
<section class="band map-band">
{xp["html"]}
</section>
<section class="band" id="communities"><div class="wrap">
<div class="sec-head"><div class="eyebrow">By area</div><h2>Carmel Valley Condo and Townhome Complexes by Area</h2><p>Each area has its own feel, prices and mix of homes. Start with the area, then compare the communities in it.</p></div>
{chr(10).join(sec)}
</div></section>
<section class="band" id="choose"><div class="wrap">
<div class="sec-head"><div class="eyebrow">How to choose</div><h2>How to Choose a Carmel Valley Condo Community</h2></div>
<p class="lede">Start with location, then compare what you pay each month and what you get for it. Two homes at the same price can cost very different amounts to own once monthly dues and Mello-Roos are added, and a community&rsquo;s age, size and layout shape day-to-day life more than its name does.</p>
<ul class="facts">
<li><strong>Area and commute</strong>Communities south of Del Mar Heights Road are closest to the shops, offices and I-5/SR-56. Pacific Highlands Ranch is newer and further east; Torrey Hills sits near Sorrento Valley.</li>
<li><strong>Condo or townhome</strong>Condos are often single-level with shared walls above or below. Townhomes usually have two or more levels, an attached garage and no one overhead.</li>
<li><strong>Full monthly cost</strong>Add the monthly dues, any Mello-Roos tax and property tax to the mortgage. Newer communities often carry Mello-Roos; older ones may have lower dues but older systems.</li>
<li><strong>Schools</strong>Most of Carmel Valley is in the Del Mar Union and San Dieguito Union districts, but school assignment depends on the address. Each community guide lists its schools.</li>
<li><strong>Size and turnover</strong>Larger communities have more sales each year, so prices are easier to compare and there is more to choose from. Smaller ones come up less often.</li>
<li><strong>Rules and amenities</strong>Pools, gyms, pet rules and rental limits differ by community. Ask for the HOA documents before you commit, and check the reserves.</li>
</ul></div></section>
<section class="band listings" id="listings"><div class="wrap">
<div class="sec-head"><div class="eyebrow">Live MLS listings</div><h2>Condos and Townhomes on the Market Now</h2><p>Live MLS listings across Carmel Valley (92130). Tap to search full screen.</p></div>
<div class="rs-embed"><iframe data-src="https://sezsezer.realscout.com/homesearch/map?ptype=TC&amp;geo_type=zipcode&amp;geo_id=92130&amp;for_sale=1&amp;for_rent=0" title="Carmel Valley Condo and Townhome Listings"></iframe></div>
</div></section>
<section class="band" id="faq"><div class="wrap narrow faq">
<h2>Carmel Valley Communities: Common Questions</h2>
{faq_html}
</div></section>'''
    extra_head = ('<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.css" integrity="sha384-c6Rcwz4e4CITMbu/NBmnNS8yN2sC3cUElMEMfP3vqqKFp7GOYaaBBCqmaWBjmkjb" crossorigin="anonymous" referrerpolicy="no-referrer">\n'
                  + shell.RS_HEAD + '<script src="/assets/chapters.js?v=1" defer></script>\n' + xp["head_js"] + "\n")
    tail = jsonld + "\n" + xp["js"] + '''
<script>
// area cards: "Show on map" picks the community in the list beside the map
document.querySelectorAll('.cc-map').forEach(function(b){b.addEventListener('click',function(){
  var r=document.querySelector('.nr-pick[data-n="'+b.dataset.n.replace(/"/g,'\\"')+'"]');if(!r)return;
  document.getElementById('map-section').scrollIntoView({behavior:'smooth',block:'start'});setTimeout(function(){r.click();},350);});});
</script>'''
    page = shell.page(PATH, e(title), e(desc), hero_html=hero, body=body, og_image=shell.og_photo(hero_key),
                      contact_html=shell.contact("Thinking About a Carmel Valley Condo or Townhome?",
                                                 "Tell me what matters to you (size, budget, schools, commute) and I&rsquo;ll point you to the communities that fit, with current listings and recent sales for each.",
                                                 "Carmel Valley condo and townhome question"),
                      extra_head=extra_head, tail=tail)
    shell.write(PATH, page)
    print(f"wrote {os.path.relpath(OUT, ROOT)}: {len(comms)} communities, {total_homes:,} homes, {len(groups)} areas, {len(page)//1024} KB")


if __name__ == "__main__":
    main()
