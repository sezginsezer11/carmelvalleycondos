#!/usr/bin/env python3
"""Privacy Policy (/privacy-policy/) and Terms of Use (/terms-of-use/) for carmelvalleycondos.com.

Built with the site's own shell (tools/build.py), so the masthead, contact section and footer stay in sync.
Both pages are "noindex, follow", have a canonical URL, and are kept out of the sitemap and llms files
(build_llm_files.py only lists its own PAGES).

The policy is written for a site that HAS analytics, advertising pixels and its own sign-up forms (Sez's instruction,
December 9, 2026). On that date the live site had none of these yet: no analytics or pixels, no cookies of its own,
no forms; the home value estimate and listing search are RealScout's. When a tracker or a form is added:
  - load advertising tags only if window.cvcPrivacy.adsAllowed() is true (the opt-out switch and Global Privacy
    Control both turn it off; see PRIVACY_JS in tools/build.py);
  - make sure the policy's "Where form information goes" still matches where the form sends its data;
  - bump UPDATED below.
Outside hosts the site really loads: Google Fonts; photos.liveincarmelvalley.com (Sez's photo host); unpkg.com and
cdnjs.cloudflare.com (map code); OpenFreeMap and Esri (map tiles); sellmyhomesforcash.com (recent sales on the guides);
RealScout (listing search, home value estimate).

    python3 tools/build_legal.py     # (tools/build.py runs it too)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as shell  # noqa: E402

UPDATED = "December 9, 2026"
P, PT, EM = shell.PHONE, shell.PHONE_TXT, shell.EMAIL
OFFICE = "12750 High Bluff Drive, San Diego, CA 92130"


def hero(h1, crumb, lead):
    return (f'<section class="hero"><div class="wrap narrow">'
            f'<nav class="breadcrumb" aria-label="Breadcrumb"><ol><li><a href="/">Home</a></li>'
            f'<li aria-current="page">{crumb}</li></ol></nav>'
            f'<div class="eyebrow">Last updated {UPDATED}</div><h1>{h1}</h1><p class="lead">{lead}</p></div></section>')


PRIVACY = f'''<section class="band"><div class="wrap narrow prose legal">
<h2>The short version</h2>
<ul>
<li>When you fill in a form on this site, Sez receives what you enter and uses it to answer you and to help with your search or sale.</li>
<li>The site uses analytics to see how pages are used, and advertising tools (such as the Meta Pixel and Google Ads) to measure and show ads. These use cookies.</li>
<li>Sez doesn&rsquo;t sell your information for money. Under California law, advertising cookies can count as &ldquo;sharing&rdquo;, and you can turn that off on the <a href="#privacy-choices">Your Privacy Choices</a> switch below, or with Global Privacy Control.</li>
<li>You can ask to see, fix or delete what Sez has about you at any time: <a href="mailto:{EM}">{EM}</a> or <a href="tel:{P}">{PT}</a>.</li>
</ul>

<h2>Who runs this site</h2>
<p>Carmel Valley Condos (www.carmelvalleycondos.com) is run by Sez Sezer, a real estate agent with Keller Williams Realty, California DRE #01988197, at {OFFICE}. In this policy, &ldquo;we&rdquo; and &ldquo;Sez&rdquo; mean Sez Sezer and that office. Each Keller Williams office is independently owned and operated.</p>

<h2>What you tell us</h2>
<p><strong>Sign-up and contact forms.</strong> Forms on this site (for example, to get listing alerts, a home value report, a community&rsquo;s sales or to send Sez a question) ask for some of the following: your name, email address, phone number, a property address, whether you&rsquo;re buying or selling, your timeline and price range, and anything you write in the message box. Each form shows what it asks for, and you choose what to send.</p>
<p><strong>Messages.</strong> If you text, call or email Sez directly, Sez receives whatever you put in that message.</p>
<p><strong>RealScout.</strong> The live listing search on the <a href="/carmel-valley-condos-for-sale/">condos for sale</a> and <a href="/carmel-valley-townhomes-for-sale/">townhomes for sale</a> pages and the instant estimate on the <a href="/home-value/">home value</a> page are provided by RealScout, a listing search company Sez works with. If you create an account, save a search or enter an address there, RealScout passes those details to Sez.</p>

<h2>Where form information goes</h2>
<p>When you send a form, it goes to Sez by email and is saved in Sez&rsquo;s customer records (a CRM), so Sez can follow up and keep track of what you asked for. Getting it there uses service providers that store the form data and pass it along (a database host and an automation service). They handle it only to run that service for Sez, not for their own marketing.</p>

<h2>What is collected automatically</h2>
<p><strong>Server logs.</strong> The site is hosted on Cloudflare. Like any web host, Cloudflare&rsquo;s servers record basic details of each visit (your IP address, browser type, the page asked for and the time) to deliver the site and protect it from abuse.</p>
<p><strong>Analytics.</strong> Analytics tools (such as Google Analytics) record which pages are visited, how long people stay, how they arrived (a search, an ad, another site), the type of device and browser, and an approximate location based on the IP address. Sez uses this to see which guides are useful and to improve the site.</p>
<p><strong>Advertising tools.</strong> Advertising pixels (such as the Meta Pixel and Google Ads tags) note that a browser visited this site, which pages it saw and whether a form was sent, so Sez can measure ads and show ads to people who visited. Meta and Google receive that information and use it under their own policies.</p>
<p><strong>Browser storage.</strong> The site saves your cookie and privacy choice in your browser, so it can respect it on later visits and doesn&rsquo;t ask again.</p>

<h2 id="cookies">Cookies and outside services</h2>
<p>Cookies are small files a website saves in your browser. This site and the services below use them:</p>
<ul>
<li><strong>Analytics cookies</strong> (such as Google Analytics) count visits and tell new visitors from returning ones. Google&rsquo;s policy: <a href="https://policies.google.com/privacy" target="_blank" rel="noopener">policies.google.com/privacy</a>. You can also install Google&rsquo;s opt-out add-on: <a href="https://tools.google.com/dlpage/gaoptout" target="_blank" rel="noopener">tools.google.com/dlpage/gaoptout</a>.</li>
<li><strong>Advertising cookies and pixels</strong> (such as the Meta Pixel and Google Ads) measure ads and show ads to past visitors. Meta&rsquo;s policy: <a href="https://www.facebook.com/privacy/policy/" target="_blank" rel="noopener">facebook.com/privacy/policy</a>. These are turned off for you if you opt out below or your browser sends Global Privacy Control.</li>
<li><strong>RealScout</strong> (listing search and home value estimate) sets its own cookies, such as <code>_RS_session</code> and <code>rep_id</code>, and its pages load the Meta Pixel. RealScout&rsquo;s policies apply to what it collects: <a href="https://www.realscout.com/terms-and-policies" target="_blank" rel="noopener">realscout.com/terms-and-policies</a>. Its listing search waits until you first tap, scroll or press a key.</li>
<li><strong>Other files your browser fetches.</strong> Fonts come from Google Fonts. The neighborhood maps use code from unpkg.com and cdnjs.cloudflare.com, base map tiles from OpenFreeMap, and satellite tiles from Esri. Photos come from photos.liveincarmelvalley.com, and recent sales on the community guides from sellmyhomesforcash.com, both run by Sez. Each of these receives your IP address and browser details, as any website does, but they don&rsquo;t set tracking cookies.</li>
</ul>
<p>On your first visit, a cookie notice at the bottom of the page lets you accept cookies or opt out of advertising cookies. Your answer is saved in this browser, and you can change it any time under <a href="#privacy-choices">Your Privacy Choices</a>. If your browser sends Global Privacy Control, the notice isn&rsquo;t shown, because you&rsquo;re already opted out.</p>
<p>You can block or delete cookies in your browser&rsquo;s settings (in Safari on an iPhone: Settings, Safari, then Advanced or Privacy). The site still works without them, though RealScout&rsquo;s saved searches won&rsquo;t.</p>

<h2>How information is used</h2>
<ul>
<li>To answer you and send the listings, sales, reports and market updates you asked for.</li>
<li>To help with a purchase or sale, if you decide to work with Sez.</li>
<li>To understand how the site is used and make it better.</li>
<li>To measure and show Sez&rsquo;s ads, unless you opt out.</li>
<li>To keep the site secure and to meet legal and brokerage record-keeping rules.</li>
</ul>

<h2>Who it&rsquo;s shared with</h2>
<ul>
<li>Keller Williams Realty, which keeps records of real estate business as California law requires.</li>
<li>Service providers that help Sez work: hosting, email, the CRM, form storage and automation, RealScout, analytics. They may use it only to provide their service.</li>
<li>Advertising companies (such as Meta and Google), through the cookies and pixels described above.</li>
<li>Other people in a transaction you&rsquo;re part of (a lender, escrow, the other agent), when you ask Sez to move forward.</li>
<li>Anyone the law requires, or when needed to protect the site and its visitors from fraud or abuse.</li>
</ul>
<p>Sez doesn&rsquo;t sell your personal information for money, and doesn&rsquo;t sell or share information about anyone known to be under 16.</p>

<h2 id="privacy-choices">Your Privacy Choices</h2>
<p>California law treats advertising cookies and pixels as &ldquo;sharing&rdquo; personal information for targeted ads, and you have the right to opt out. Use this switch to turn advertising cookies off in this browser. It&rsquo;s saved in this browser only, so repeat it on each device you use.</p>
<div class="privacy-choice">
<button type="button" class="btn" id="pc-toggle" aria-describedby="pc-status">Opt out of sharing for ads</button>
<p id="pc-status" class="note" role="status" aria-live="polite">You haven&rsquo;t opted out in this browser.</p>
</div>
<p>You can also opt out by email or phone (<a href="mailto:{EM}">{EM}</a>, <a href="tel:{P}">{PT}</a>), and Sez will apply it to any records that have your name or email.</p>

<h2>Global Privacy Control and Do Not Track</h2>
<p>If your browser sends a Global Privacy Control (GPC) signal, the site treats it as a request to opt out of sharing, the same as the switch above, and doesn&rsquo;t load advertising cookies or pixels. Browsers don&rsquo;t agree on what Do Not Track means, so the site doesn&rsquo;t act on that signal by itself; use GPC or the switch instead.</p>

<h2>California privacy rights</h2>
<p>If you live in California, you can ask:</p>
<ul>
<li>to know what personal information Sez has collected about you, where it came from, why, and who it was shared with;</li>
<li>for a copy of it;</li>
<li>to correct it;</li>
<li>to delete it;</li>
<li>to opt out of sharing for targeted ads (above), and to limit use of any sensitive information (Sez doesn&rsquo;t ask for any through the site).</li>
</ul>
<p>Email <a href="mailto:{EM}">{EM}</a> or call <a href="tel:{P}">{PT}</a>. Sez will confirm who you are, for example by replying to the email address in the records, and answer within 45 days. Someone you authorize can ask for you. Asking won&rsquo;t change how you&rsquo;re treated, the service you get or any price. If the law requires Sez to keep a record, Sez will tell you which and why. These rights are offered to everyone, whether or not you live in California.</p>

<h2>Emails and texts</h2>
<p>If you sign up for listing alerts or market updates, you can stop them at any time with the unsubscribe link in any email, or by replying STOP to a text. If you give a phone number on a form, Sez may call or text you about what you asked for; message and data rates may apply. Agreeing to texts is never a condition of getting help.</p>

<h2>How long information is kept</h2>
<p>Form submissions and notes about your search or sale are kept while you&rsquo;re in touch with Sez and for as long as real estate record rules require (in California, generally at least three years after a transaction), then deleted when they&rsquo;re no longer needed. If you ask Sez to delete them sooner, Sez will, unless the law requires keeping them. Analytics data is kept for the period set in the analytics tool (no more than 14 months). Cloudflare keeps its server logs for a short period set by Cloudflare.</p>

<h2>Children</h2>
<p>This site is for adults buying or selling homes. It isn&rsquo;t meant for anyone under 16, and Sez doesn&rsquo;t knowingly collect information from them. If you think a child has sent information through a form, contact Sez and it will be deleted.</p>

<h2>Security</h2>
<p>Every page and form is sent over an encrypted (HTTPS) connection, and form data is kept in services that require a password to reach. No method of sending information online is perfectly secure, so please don&rsquo;t put bank account numbers, Social Security numbers or wiring instructions in a form, email or text. Wiring instructions don&rsquo;t change by email: before you send any wire, call your escrow company at a number you already know.</p>

<h2>Changes to this policy</h2>
<p>When this policy changes, the new version is posted here with a new date at the top. If a change affects information you already gave, Sez will tell you by email before it applies.</p>

<h2>Questions</h2>
<p>Sez Sezer, Keller Williams Realty, California DRE #01988197<br>{OFFICE}<br><a href="tel:{P}">{PT}</a> &middot; <a href="mailto:{EM}">{EM}</a></p>
</div></section>'''



TERMS = f'''<section class="band"><div class="wrap narrow prose legal">
<h2>Using this site</h2>
<p>By using www.carmelvalleycondos.com you agree to these terms. If you don&rsquo;t agree, please don&rsquo;t use the site. It&rsquo;s run by Sez Sezer, a real estate agent with Keller Williams Realty, California DRE #01988197, {OFFICE}. Each Keller Williams office is independently owned and operated.</p>

<h2>General information, not advice</h2>
<p>The guides, maps and figures here are general information about Carmel Valley condo and townhome communities. They aren&rsquo;t legal, tax, financial, lending or home inspection advice. Talk to the right professional before you rely on anything for a decision.</p>

<h2>How accurate the information is</h2>
<ul>
<li>Sale prices and sold data come from the MLS and public records. They&rsquo;re believed to be reliable but aren&rsquo;t guaranteed.</li>
<li>Listings can sell, change price or come off the market before the search shows it.</li>
<li>School assignments are shown as a guide only. Confirm the school for any address with the school district.</li>
<li>Floor-plan sizes and bedroom and bath counts are estimates from the original floor plans, not measurements of the homes. Homes as built, or as measured for an MLS listing, can be larger or smaller.</li>
<li>HOA dues and Mello-Roos figures are estimates. Confirm them with the association and the property tax bill before you buy.</li>
<li>Community boundaries on the maps are drawn by hand and are approximate.</li>
</ul>

<h2>No agent relationship from using the site</h2>
<p>Reading the site, or texting, calling or emailing Sez, doesn&rsquo;t make Sez your agent. Only a signed written agreement does that. Nothing here is a solicitation of a property that&rsquo;s already listed with another agent. This site isn&rsquo;t any community&rsquo;s homeowners association or its management company.</p>

<h2>Sign-up forms, calls and texts</h2>
<ul>
<li>When you send a form, please give your own, accurate contact details. Don&rsquo;t submit forms for someone else without their permission, or use them to send spam or advertising.</li>
<li>By giving your phone number or email on a form, you agree that Sez may call, text or email you about what you asked for. Message and data rates may apply. Reply STOP to any text, or use the unsubscribe link in any email, to stop them. Agreeing to be contacted isn&rsquo;t a condition of buying or selling anything.</li>
<li>Signing up for listing alerts, a value report or market updates is free and creates no obligation to work with Sez.</li>
<li>How form information is used, shared and kept, and how to opt out of sharing for ads, is set out in the <a href="/privacy-policy/">Privacy Policy</a>.</li>
</ul>

<h2>Listing search</h2>
<p>The listing search and home value estimate are provided by RealScout, and RealScout&rsquo;s terms apply when you use them. Listing data from the MLS is for your personal, non-commercial use in finding a home, and may not be used for anything else.</p>

<h2>Our content</h2>
<p>The writing, maps, photos and data on this site belong to Sez Sezer or are used with permission. You&rsquo;re welcome to read them, print a page for yourself, share a link, and link to any page. Please don&rsquo;t copy, republish or sell the content, or collect it with scrapers or other automated tools, without written permission.</p>

<h2>Links to other sites</h2>
<p>Links to schools, maps, RealScout and other sites are there for convenience. Those sites aren&rsquo;t controlled by Sez, and their own terms and privacy policies apply.</p>

<h2>No warranties</h2>
<p>The site is provided &ldquo;as is&rdquo; and &ldquo;as available&rdquo;, without warranties of any kind, including that it will be accurate, complete or always online.</p>

<h2>Limit of liability</h2>
<p>To the fullest extent the law allows, Sez Sezer and Keller Williams Realty aren&rsquo;t liable for any loss or damage that comes from using the site or relying on its information.</p>

<h2>Fair housing</h2>
<p>Sez Sezer is committed to the federal Fair Housing Act and California&rsquo;s fair housing laws, and serves every client equally regardless of race, color, religion, sex, gender identity, sexual orientation, disability, familial status, national origin, source of income or any other protected group. Equal Housing Opportunity.</p>

<h2>Law and disputes</h2>
<p>These terms are governed by California law. Any dispute about the site will be heard in the state or federal courts in San Diego County, California.</p>

<h2>Changes</h2>
<p>These terms may be updated from time to time. The date at the top shows the latest version, and using the site after a change means you accept it.</p>

<h2>Questions</h2>
<p>Sez Sezer, Keller Williams Realty, California DRE #01988197<br>{OFFICE}<br><a href="tel:{P}">{PT}</a> &middot; <a href="mailto:{EM}">{EM}</a> &middot; See also the <a href="/privacy-policy/">Privacy Policy</a>.</p>
</div></section>'''


LEGAL_PAGES = [
    dict(path="/privacy-policy/", crumb="Privacy Policy", h1="Privacy Policy",
         title="Privacy Policy | Carmel Valley Condos",
         desc="How carmelvalleycondos.com collects and uses your information: sign-up forms, analytics, ad cookies, RealScout, and how to opt out or delete your data.",
         lead="What this site collects through its forms, cookies and outside services, how it&rsquo;s used, and the choices you have.",
         body=PRIVACY, subject="Privacy question"),
    dict(path="/terms-of-use/", crumb="Terms of Use", h1="Terms of Use",
         title="Terms of Use | Carmel Valley Condos",
         desc="The terms for using carmelvalleycondos.com: general information only, how accurate the figures are, sign-up forms and texts, and fair housing.",
         lead="The ground rules for using the guides, maps, listings and figures on this site.",
         body=TERMS, subject="Question about the site"),
]


def main():
    for p in LEGAL_PAGES:
        assert len(p["desc"]) <= 155, (p["path"], len(p["desc"]))
        html = shell.page(p["path"], p["title"], p["desc"], hero_html=hero(p["h1"], p["crumb"], p["lead"]),
                          body=p["body"], og_image=shell.SITE + shell.SEZ_IMG, robots="noindex, follow",
                          contact_html=shell.contact("Questions about this page?",
                                                     "Text, call or email Sez. You&rsquo;ll get a straight answer from a person.",
                                                     p["subject"]))
        shell.write(p["path"], html)


if __name__ == "__main__":
    shell.css_v()
    main()
