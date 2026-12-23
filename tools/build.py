#!/usr/bin/env python3
"""Builds every page of carmelvalleycondos.com.

    python3 tools/build.py              # everything (fetches live sales for the guides)
    python3 tools/build.py pages        # only the pages in PAGES (hubs, market report, home value, 404)

Design: the same system as pacifichighlandsranchhomes.com and liveincarmelvalley.com. assets/site.css is
copied from liveincarmelvalley.com; this site's additions are at the bottom of it. White pages, Inter, blue
pill buttons, one big rounded photo hero with the headline on it, gray "alt" sections alternating with white,
rounded boxes, the FAQ accordion.

This file owns the shared pieces (head, header and phone menu, hero, Sez contact section, footer) so they are
never copied by hand. The other builders use it:
  tools/build_communities.py       community guides (tools/communities/*.json + tools/community-template.html)
  tools/build_communities_hub.py   home page (community directory)
  tools/pages/*.html               body of each page in PAGES below
then tools/build_llm_files.py writes the .md mirrors, llms files, _headers and sitemap.xml.

Photos come from the shared library (~/Desktop/allwebsites/photo-library). Only use a photo of the place the
page is about. Stdlib only.
"""
import hashlib
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SITE = "https://www.carmelvalleycondos.com"
PHONE, PHONE_TXT, EMAIL = "+18584366585", "(858) 436-6585", "sez@carmelvalley.com"
sys.path.insert(0, os.path.expanduser("~/Desktop/allwebsites/photo-library"))
from photos import photo_src, _catalog  # noqa: E402

CSS_PATH = os.path.join(ROOT, "assets", "site.css")
NAV = [("/", "All Communities"), ("/carmel-valley-condos-for-sale/", "Condos"),
       ("/carmel-valley-townhomes-for-sale/", "Townhomes"), ("/carmel-valley-condo-market-report/", "Market Report"),
       ("/home-value/", "Home Value")]
GUIDES = [("/arborlake-carmel-valley/", "Arborlake"), ("/camino-villas-condos-for-sale/", "Camino Villas"),
          ("/carmel-pointe-carmel-valley/", "Carmel Pointe"), ("/del-mar-villas-carmel-valley/", "Del Mar Villas"),
          ("/east-bluff-carmel-valley/", "East Bluff"),
          ("/pell-place-carmel-valley/", "Pell Place"),
          ("/the-heights-townhomes-for-sale/", "The Heights"), ("/the-lakes-condos-for-sale/", "The Lakes")]
# same headshot as the other sites (more room above the head in the round crop); ?v= is a content hash so caches refresh
SEZ_IMG = "/images/sez-sezer-carmel-valley-realtor.jpg?v=" + __import__("hashlib").sha1(
    open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "images", "sez-sezer-carmel-valley-realtor.jpg"), "rb").read()).hexdigest()[:8]

e = html.escape


# ---------------------------------------------------------------- site.css
def _hash(path):
    return hashlib.sha1(open(path, "rb").read()).hexdigest()[:8]


def sync_explorer_css():
    """Stylesheet version: a content hash, so caches refresh on any change. (The old explorer CSS block is gone:
    maps now use the PHR map port, assets/cv-map.js + the .phr-map/.pm-* rules in site.css.)"""
    return _hash(CSS_PATH)


CSS_V = None


def css_v():
    global CSS_V
    if CSS_V is None:
        CSS_V = sync_explorer_css()
    return CSS_V


# ---------------------------------------------------------------- photos
def lib_img(key, alt, sizes="100vw", eager=False, widths=(640, 960, 1600, 2400)):
    p = _catalog()[key]
    srcset = ", ".join(f"{photo_src(key, w)} {w}w" for w in widths)
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return (f'<img src="{photo_src(key, 1600)}" srcset="{srcset}" sizes="{sizes}" width="{p["width"]}" '
            f'height="{p["height"]}" alt="{e(alt)}" {load} decoding="async">')


def og_photo(key):
    return photo_src(key, 1600).replace("format=auto", "format=jpeg")


# ---------------------------------------------------------------- shared pieces
def head(title, desc, path, og_image, extra_head="", robots=None, og_type="website", md=True):
    rob = f'<meta name="robots" content="{robots}">\n' if robots else ""
    # noindex pages get no canonical, except "noindex, follow" ones (privacy policy, terms of use)
    canon = "" if robots and robots != "noindex, follow" else f'<link rel="canonical" href="{SITE}{path}">\n'
    alt_md = f'<link rel="alternate" type="text/markdown" href="{SITE}{path}index.md">\n' if md and not robots else ""
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
{rob}{canon}<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="Carmel Valley Condos">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:image" content="{og_image}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" type="image/png" sizes="192x192" href="/icon-192.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
{alt_md}<link rel="preconnect" href="https://photos.liveincarmelvalley.com">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" media="print" onload="this.media='all'">
<noscript><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap"></noscript>
<link rel="stylesheet" href="/assets/site.css?v={css_v()}">
{extra_head}</head>'''


def masthead(path):
    links = "".join(f'<a href="{h}"{" aria-current=page" if h == path else ""}>{t}</a>' for h, t in NAV)
    return f'''<a class="skip" href="#main">Skip to content</a>
<header class="masthead"><div class="wrap">
<a href="/" class="brand"><span class="b-name">Carmel Valley Condos</span><span class="b-sub">Sez Sezer &middot; Keller Williams</span></a>
<button class="menu-toggle" type="button" aria-label="Open menu" aria-controls="pnav" aria-expanded="false"><span class="mt-bar"></span><span class="mt-bar"></span><span class="mt-bar"></span></button>
<nav class="primary-nav" id="pnav" aria-label="Main">{links}<a href="#contact" class="nav-cta">Contact</a></nav>
</div></header>'''


def hero(h1, crumbs, *, img="", eyebrow="", lead="", ctas=(), extra=""):
    """One big rounded photo with the headline on it. img: an <img> tag (eager). crumbs: [(href or None, name)]."""
    li = "".join(f'<li><a href="{h}">{n}</a></li>' if h else f'<li aria-current="page">{n}</li>' for h, n in crumbs)
    btns = "".join(f'<a class="btn{" ghost" if i else ""}" href="{h}">{t}</a>' for i, (h, t) in enumerate(ctas))
    return f'''<section class="hero has-photo"><div class="hero-grid">
<div class="hero-photo">{img}</div>
<div class="hero-text">
<nav class="breadcrumb" aria-label="Breadcrumb"><ol>{li}</ol></nav>
{f'<div class="eyebrow">{eyebrow}</div>' if eyebrow else ''}<h1>{h1}</h1>
{f'<p class="lead">{lead}</p>' if lead else ''}{f'<div class="ctas">{btns}</div>' if btns else ''}{extra}
</div></div></section>'''


def chapters(items):
    """Home page film (pacifichighlandsranchhomes.com pattern): full-bleed photos that settle into a rounded frame,
    one headline and one button per screen. items: [(photo key, alt, tag, headline, href, button)]. assets/chapters.js."""
    n = len(items)
    media, texts, dots = [], [], []
    for i, (key, alt, tag, line, href, cta) in enumerate(items):
        p = _catalog()[key]
        ss = ", ".join(f"{photo_src(key, w)} {w}w" for w in (640, 960, 1600, 2400))
        a = "" if i == 0 else "data-"
        img = (f'<img {a}src="{photo_src(key, 1600)}" {a}srcset="{ss}" sizes="100vw" width="{p["width"]}" height="{p["height"]}" '
               f'alt="{e(alt)}"{" fetchpriority=high" if i == 0 else ""} decoding="async">')
        media.append(f'<div class="ch-media{" on" if i == 0 else ""}">{img}</div>')
        texts.append(f'<section class="ch-slide" style="top:{i * 100}%" aria-label="Part {i + 1} of {n}"><div class="ch-text">'
                     f'<{tag}>{line}</{tag}><div class="ctas"><a class="btn" href="{href}">{cta}</a></div></div></section>')
        dots.append(f'<button type="button" class="ch-dot{" on" if i == 0 else ""}" data-ch="{i}" aria-label="Go to part {i + 1} of {n}"'
                    f'{" aria-current=true" if i == 0 else ""}></button>')
    return ('<div class="chapters" id="chapters"><div class="ch-stage">' + "".join(media)
            + '<div class="ch-texts">' + "".join(texts) + '</div><div class="ch-dots">' + "".join(dots) + '</div></div>'
            + '<div class="ch-panels" aria-hidden="true">' + '<div class="chapter"></div>' * n + '</div></div>')


def sez_hello(line):
    """Sez, right after the home page film."""
    return f'''<section class="sez-hello"><div class="wrap narrow">
<img src="{SEZ_IMG}" alt="Sez Sezer, Keller Williams Realty" width="112" height="112" decoding="async">
<p class="hello-line">{line}</p>
<p class="hello-who">Sez Sezer &middot; Keller Williams Realty</p>
<div class="ctas"><a class="btn" href="sms:{PHONE}">Text Sez</a><a class="btn ghost" href="tel:{PHONE}">Call {PHONE_TXT}</a></div>
</div></section>'''


def tiles(items):
    """Big photo tiles, title on the photo, one short line; a swipe row on phones. items: [(href, title, line, img tag)]."""
    return '<div class="tiles">' + "".join(
        f'<a class="tile" href="{h}"><span class="tile-img">{img}<span class="tile-title">{t}</span></span>'
        f'<span class="tile-line">{line}</span></a>' for h, t, line, img in items) + '</div>'


def contact(h2, lead, subject="Carmel Valley condo question"):
    """Sez's contact section: text, call or email, worded for the page."""
    mail = f"mailto:{EMAIL}?subject={e(subject).replace(' ', '%20')}"
    return f'''<section class="band" id="contact"><div class="wrap narrow">
<div class="agent">
<img src="{SEZ_IMG}" alt="Sez Sezer, Carmel Valley real estate agent with Keller Williams Realty" width="140" height="140" loading="lazy" decoding="async">
<div class="prose">
<h2>{h2}</h2>
<p>{lead}</p>
<div class="ctas"><a class="btn" href="sms:{PHONE}">Text Sez</a><a class="btn ghost" href="tel:{PHONE}">Call {PHONE_TXT}</a><a class="btn ghost" href="{mail}">Email Sez</a></div>
<p class="note" style="margin-top:16px">Sez Sezer &middot; Keller Williams Realty &middot; DRE #01988197 &middot; {PHONE_TXT} &middot; {EMAIL} &middot; 12750 High Bluff Drive, San Diego, CA 92130</p>
</div>
</div>
</div></section>'''


def footer():
    guides = "".join(f'<li><a href="{h}">{n}</a></li>' for h, n in GUIDES)
    explore = "".join(f'<li><a href="{h}">{t}</a></li>' for h, t in NAV)
    return f'''<footer class="footer"><div class="wrap">
<div class="footer-top four">
<div><div class="b-name">Carmel Valley Condos</div><div class="b-sub">Sez Sezer &middot; Keller Williams</div>
<p>A guide to the condo and townhome communities of Carmel Valley, San Diego 92130: where each one is, what it costs to own and what has sold.</p></div>
<div><h2>Community guides</h2><ul>{guides}</ul></div>
<div><h2>Explore</h2><ul>{explore}</ul></div>
<div><h2>Contact</h2><ul><li>Sez Sezer, Keller Williams Realty</li><li>12750 High Bluff Drive</li><li>San Diego, CA 92130</li>
<li><a href="tel:{PHONE}">{PHONE_TXT}</a></li><li><a href="mailto:{EMAIL}">{EMAIL}</a></li><li>California DRE #01988197</li></ul></div>
</div>
<div class="disclaimer">&copy; 2026 Carmel Valley Condos &middot; Sez Sezer, California DRE #01988197, Keller Williams Realty. Each office is independently owned and operated. Information deemed reliable but not guaranteed. This is not intended to solicit properties already listed. Equal Housing Opportunity. This site is not the homeowners association or its management company. &middot; <a href="/sitemap.xml">Sitemap</a> &middot; <a href="/privacy-policy/">Privacy Policy</a> &middot; <a href="/terms-of-use/">Terms of Use</a> &middot; <a href="/privacy-policy/#privacy-choices">Your Privacy Choices</a></div>
</div></footer>'''


MENU_JS = '''<script>(function(){
var nav=document.getElementById('pnav'),btn=document.querySelector('.menu-toggle'),head=document.querySelector('.masthead');
function setOpen(o){if(o)nav.scrollTop=0;nav.classList.toggle('open',o);head.classList.toggle('menu-open',o);btn.setAttribute('aria-expanded',o?'true':'false');btn.setAttribute('aria-label',o?'Close menu':'Open menu');}
btn.addEventListener('click',function(){setOpen(!nav.classList.contains('open'));});
head.addEventListener('click',function(e){if(e.target===head&&nav.classList.contains('open'))setOpen(false);});
nav.addEventListener('click',function(e){if(e.target.tagName==='A')setOpen(false);});
document.addEventListener('keydown',function(e){if(e.key==='Escape'&&nav.classList.contains('open')){setOpen(false);btn.focus();}});
function edge(){head.classList.toggle('scrolled',window.scrollY>4);}
window.addEventListener('scroll',edge,{passive:true});edge();
})();</script>'''


PRIVACY_JS = '''<script>(function(){
/* Cookie banner + "Your Privacy Choices" (California opt-out of sharing for targeted ads).
   Any advertising tag added to this site must load only when cvcPrivacy.adsAllowed() is true, and should listen for
   the 'cvc-privacy-change' event on document to load after a visitor accepts. Global Privacy Control counts as an
   opt-out, and such visitors never see the banner. The banner's look is in site.css (.cookie-bar). */
var K='cvc-privacy-choice',OLD='cvc-privacy-optout';
function get(){try{var v=localStorage.getItem(K);if(!v&&localStorage.getItem(OLD)==='1')v='optout';return v;}catch(e){return null;}}
function gpc(){return navigator.globalPrivacyControl===true;}
var P=window.cvcPrivacy={gpc:gpc,choice:get,
optedOut:function(){return gpc()||get()==='optout';},adsAllowed:function(){return !(gpc()||get()==='optout');},
set:function(o){try{localStorage.setItem(K,o?'optout':'accept');localStorage.removeItem(OLD);}catch(e){}
hideBar();show();document.dispatchEvent(new CustomEvent('cvc-privacy-change',{detail:{adsAllowed:P.adsAllowed()}}));}};
var bar=null;
function hideBar(){if(bar){bar.remove();bar=null;document.documentElement.style.scrollPaddingBottom='';}}
if(!gpc()&&!get()){
bar=document.createElement('section');bar.className='cookie-bar';bar.setAttribute('aria-label','Cookie notice');
bar.innerHTML='<p>This site uses cookies for analytics and ads. You can opt out of ad cookies now or any time in <a href="/privacy-policy/#privacy-choices">Your Privacy Choices</a>.</p>'
+'<div class="cookie-btns"><button type="button" class="btn" data-c="accept">Accept</button><button type="button" class="btn ghost" data-c="optout">Opt out of ad cookies</button></div>';
bar.addEventListener('click',function(e){var c=e.target.getAttribute&&e.target.getAttribute('data-c');if(c)P.set(c==='optout');});
document.body.appendChild(bar);
/* keep keyboard focus from hiding behind the bar (WCAG 2.4.11) */
document.documentElement.style.scrollPaddingBottom=(bar.offsetHeight+16)+'px';}
var b=document.getElementById('pc-toggle'),st=document.getElementById('pc-status');
function show(){if(!b)return;var o=P.optedOut();
b.textContent=o?'Allow sharing for ads again':'Opt out of sharing for ads';b.setAttribute('aria-pressed',o?'true':'false');b.disabled=gpc();
st.textContent=gpc()?'Your browser sends Global Privacy Control, so sharing for ads is off.':o?'You\\u2019ve opted out in this browser. Advertising cookies and pixels won\\u2019t load.':'You haven\\u2019t opted out in this browser.';}
if(b)b.addEventListener('click',function(){P.set(!P.optedOut());});show();
})();</script>'''


def bands(body):
    """Gray and white sections alternate. Counted back from the contact section (white), so the last section
    before the gray footer is always white whichever optional sections a page has."""
    n = len(re.findall(r'<section class="band\b', body))
    i = [0]

    def sub(m):
        k = n - 1 - i[0]
        i[0] += 1
        return '<section class="band alt' if k % 2 else '<section class="band'
    return re.sub(r'<section class="band\b', sub, body)


def page(path, title, desc, *, hero_html, body, og_image, contact_html, extra_head="", tail="", robots=None,
         og_type="website"):
    main = bands(f"{body}\n{contact_html}")
    out = (head(title, desc, path, og_image, extra_head, robots, og_type) + "\n<body>\n" + masthead(path)
           + f'\n<main id="main" tabindex="-1">\n{hero_html}\n{main}\n</main>\n' + footer() + "\n" + tail + "\n" + MENU_JS + "\n" + PRIVACY_JS
           + "\n</body>\n</html>\n")
    assert "{{" not in out, f"{path}: unfilled placeholder"
    return a11y(out)


SCROLL_BOX = re.compile(r'(?<!\')<div class="(table-wrap|sold-table-wrap|hist-table-wrap|walk-grid)"(?: tabindex="0" role="region" aria-label="[^"]*")?>')


def a11y(out):
    """Accessibility fixes every page gets (WCAG 2.2 AA). Running it twice changes nothing.
    The skip link and <main id="main" tabindex="-1"> are in masthead() and page(); the CSS is at the end of site.css.
    Tables and swipe rows in sideways-scrolling boxes: keyboard users can focus the box and scroll it."""
    def label(m):
        # each box is named after the heading just above it, so screen readers can tell the tables apart
        hs = re.findall(r'<h[23][^>]*>(.*?)</h[23]>', out[:m.start()], re.S)
        name = re.sub(r'<[^>]+>', '', hs[-1]).strip() if hs else "Table"
        what = "swipe row, scrolls sideways" if m.group(1) == "walk-grid" else "table scrolls sideways"
        return f'<div class="{m.group(1)}" tabindex="0" role="region" aria-label="{name} ({what})">'
    return SCROLL_BOX.sub(label, out)


def write(path, text):
    dest = os.path.join(ROOT, path.strip("/"), "index.html") if path.endswith("/") else os.path.join(ROOT, path.lstrip("/"))
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    if os.path.exists(dest):
        os.chmod(dest, os.stat(dest).st_mode | 0o200)
    open(dest, "w", encoding="utf-8").write(text)
    print("wrote", os.path.relpath(dest, ROOT))


def ld(obj):
    return f'<script type="application/ld+json">{json.dumps(obj, ensure_ascii=False)}</script>'


# ---------------------------------------------------------------- pages with a hand-written body (tools/pages/)
# The neighborhood map (port of the pacifichighlandsranchhomes.com map). cv-map.js loads Leaflet itself when the map nears the screen.
MAP_JS = (f'<script src="/assets/basemap.js?v={_hash(os.path.join(ROOT, "assets", "basemap.js"))}" defer></script>\n'
          f'<script src="/assets/cv-map.js?v={_hash(os.path.join(ROOT, "assets", "cv-map.js"))}" defer></script>')
RS_HEAD = '<link rel="stylesheet" href="/assets/rs-embed.css?v=3">\n<script src="/assets/rs-embed.js?v=3" defer></script>\n'
PAGES = [
    dict(path="/carmel-valley-condos-for-sale/", body="condos-for-sale.html", crumb="Condos",
         title="Carmel Valley Condos for Sale | San Diego 92130 | Sez Sezer",
         desc="Carmel Valley condos for sale in San Diego 92130: live MLS listings across nine established condo communities, with local guidance from Sez Sezer.",
         h1="Carmel Valley Condos for Sale", eyebrow="San Diego &middot; 92130",
         lead="Single-level, low-maintenance living across nine established condo communities. Browse live listings below, updated directly from the MLS.",
         photo=("carmel-valley/arborlake/arborlake-carmel-valley-26.jpg", "Arborlake condos around the lake in Carmel Valley"),
         ctas=[("#listings", "See condos for sale"), (f"sms:{PHONE}", "Text Sez")], extra_head=RS_HEAD,
         contact=("Start Your Condo Search",
                  "Whether you&rsquo;re buying your first condo, right-sizing, or selling, text, call or email with the communities you&rsquo;re considering and your timeline. No pressure, just straight answers from someone who knows this market.",
                  "Carmel Valley condo search")),
    dict(path="/carmel-valley-townhomes-for-sale/", body="townhomes-for-sale.html", crumb="Townhomes",
         title="Carmel Valley Townhomes for Sale | 92130 | Sez Sezer",
         desc="Carmel Valley townhomes for sale in San Diego 92130: live MLS listings across 24 communities and 5 neighborhoods, with local guidance from Sez Sezer.",
         h1="Carmel Valley Townhomes for Sale", eyebrow="San Diego &middot; 92130",
         lead="Multi-level living across 24 communities and 5 neighborhoods. Browse live listings below, updated directly from the MLS.",
         photo=("carmel-valley/the-heights/the-heights-carmel-valley-01.jpg", "Townhomes at The Heights in Carmel Valley"),
         ctas=[("#listings", "See townhomes for sale"), (f"sms:{PHONE}", "Text Sez")], extra_head=RS_HEAD,
         contact=("Start Your Townhome Search",
                  "Whether you&rsquo;re buying your first townhome, moving into more space, or selling, text, call or email with the communities you&rsquo;re considering and your timeline. No pressure, just straight answers from someone who knows this market.",
                  "Carmel Valley townhome search")),
    dict(path="/carmel-valley-condo-market-report/", body="market-report.html", crumb="Market Report",
         title="Carmel Valley Condo &amp; Townhome Market Report | Sez Sezer",
         desc="Carmel Valley condo and townhome market data for 92130: median sale price, price per square foot and days on market by year, from Sez Sezer.",
         h1="Condo &amp; Townhome Market Report", eyebrow="Carmel Valley &middot; 92130",
         lead="Median sale price, price per square foot, and days on market for Carmel Valley condos and townhomes, tracked year over year.",
         extra='<p class="note" style="color:rgba(255,255,255,.85);margin-top:18px">Updated December 2026 &middot; Attached homes &middot; San Diego 92130</p>',
         photo=("carmel-valley/arborlake/arborlake-carmel-valley-22.jpg", "Arborlake condos in Carmel Valley"),
         ctas=[("#prices", "See prices by year"), ("#contact", "Ask about your community")],
         contact=("Get a Community-Specific Breakdown",
                  "Zip-wide averages only tell part of the story: HOA fees, price per square foot and days on market all vary by community. Text, call or email and I&rsquo;ll send the numbers for your building or neighborhood.",
                  "Carmel Valley condo market question")),
    dict(path="/home-value/", body="home-value.html", crumb="Home Value",
         title="What's My Carmel Valley Condo Worth? | Sez Sezer",
         desc="Get a free home value estimate for your Carmel Valley condo or townhome, plus an in-depth market analysis from local specialist Sez Sezer.",
         h1="What's Your Carmel Valley Condo Worth?", eyebrow="Free &amp; instant",
         lead="Get an instant estimate below, then a complimentary, hands-on market analysis from an agent who tracks these communities.",
         photo=("carmel-valley/del-mar-villas/del-mar-villas-carmel-valley-11.jpg", "Del Mar Villas condo homes in Carmel Valley"),
         ctas=[("#valuation-form", "Get my estimate"), (f"sms:{PHONE}", "Text Sez")],
         extra_head='<script src="https://em.realscout.com/widgets/realscout-web-components.umd.js" type="module"></script>\n',
         contact=("Get Your Real Market Value",
                  "Skip the guesswork. Text, call or email for a tailored, no-obligation market analysis specific to your community, building and floor plan.",
                  "Carmel Valley condo value")),
]


def build_pages():
    for p in PAGES:
        body = open(os.path.join(HERE, "pages", p["body"]), encoding="utf-8").read()
        key, alt = p["photo"]
        h = hero(p["h1"], [("/", "Home"), (None, p["crumb"])], img=lib_img(key, alt, eager=True),
                 eyebrow=p["eyebrow"], lead=p["lead"], ctas=p["ctas"], extra=p.get("extra", ""))
        write(p["path"], page(p["path"], p["title"], p["desc"], hero_html=h, body=body, og_image=og_photo(key),
                              contact_html=contact(*p["contact"]), extra_head=p.get("extra_head", "")))
    # 404
    links = "".join(f'<li><a href="{h}">{n}</a></li>' for h, n in GUIDES + [("/carmel-valley-condo-market-report/", "Market report"), ("/home-value/", "What&rsquo;s my condo worth?")])
    body = f'''<section class="band"><div class="wrap narrow prose">
<h2>Community guides</h2>
<p>Every condo and townhome community in Carmel Valley is on the <a href="/">home page</a>, with a map. These have a full guide:</p>
</div><div class="wrap"><ul class="links-grid">{links}</ul></div></section>'''
    h = ('<section class="hero"><div class="wrap narrow"><div class="eyebrow">404 &middot; Page not found</div>'
         '<h1>We couldn&rsquo;t find that page</h1><p class="lead">The link may be old, or the page may have moved.</p>'
         '<div class="ctas"><a class="btn" href="/">See all communities</a>'
         f'<a class="btn ghost" href="tel:{PHONE}">Call Sez &middot; {PHONE_TXT}</a></div></div></section>')
    write("/404.html", page("/404.html", "Page Not Found | Carmel Valley Condos", "Page not found.", hero_html=h,
                            body=body, og_image=SITE + SEZ_IMG, robots="noindex",
                            contact_html=contact("Looking for a specific community?",
                                                 "Text, call or email and I&rsquo;ll point you to it, with current listings and recent sales.")))


def main(argv):
    css_v()
    build_pages()
    import build_legal
    build_legal.main()
    if "pages" in argv:
        return
    import build_communities
    import build_communities_hub
    import build_map_data
    build_map_data.main()
    build_communities.main([])
    build_communities_hub.main()
    import build_llm_files
    build_llm_files.main()


if __name__ == "__main__":
    sys.path.insert(0, HERE)
    main(sys.argv[1:])
