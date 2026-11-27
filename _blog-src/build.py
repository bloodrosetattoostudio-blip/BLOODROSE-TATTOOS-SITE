"""Builds /blog/ (journal index + articles) for the Bloodrose Tattoos site.
Usage: python3 build.py <site_repo_dir>
Reuses the design system, footer, booking sheet and WhatsApp script from realism-tattoos/index.html."""
import sys, os, re, json, math, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from posts import POSTS, FEATURED, TOPICS
from post_safety import SAFETY
import datetime
from PIL import Image
POSTS.insert(0, SAFETY)
def human(d): return datetime.date.fromisoformat(d).strftime("%-d %b %Y")
DATE = max(p["date"] for p in POSTS)

SITE = sys.argv[1]
BASE = "https://bloodrosetattoo.com"
HERE = os.path.dirname(os.path.abspath(__file__))
ref = open(os.path.join(SITE, "realism-tattoos/index.html"), encoding="utf-8").read().split("\n")
L = lambda a, b: "\n".join(ref[a-1:b])

def find(start_pat, end_pat, frm=1):
    s = next(i for i in range(frm-1, len(ref)) if start_pat in ref[i]) + 1
    e = next(i for i in range(s-1, len(ref)) if end_pat in ref[i]) + 1
    return s, e

fonts = L(*find('<style>html,body', 'family=Noto+Sans+Devanagari'))
css_s, _ = find('<style>', '</style>', find('family=Noto+Sans+Devanagari', 'x')[0])
_, css_e = find('<style id="motion">', '</style>')
SITE_CSS = L(css_s, css_e)
foot_s, _ = find('<footer>', '</footer>')
_, sheet_e = find('<div class="sheet"', '</form>')
FOOT = L(foot_s, sheet_e + 2)
FOOT = FOOT.replace('<a href="/#offers">Offers</a></div>', '<a href="/#offers">Offers</a><a href="/blog/">Journal</a></div>')
FOOT = FOOT.replace('>WhatsApp +91 75592 88879</a>', '>WhatsApp</a>')
assert 'Journal' in FOOT and '75592' not in FOOT.split('<a class="gfab"')[0]
js_s, _ = find('/* WhatsApp numbers', 'x')
_, js_e = find('/* photo columns are static', '})();')
SITE_JS = L(js_s, js_e)
BLOG_CSS = open(os.path.join(HERE, "blog.css"), encoding="utf-8").read()
BLOG_JS = open(os.path.join(HERE, "blog.js"), encoding="utf-8").read()

WA_SVG = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M17.47 14.38c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.16-.17.2-.35.22-.64.08-.3-.15-1.26-.47-2.39-1.48-.88-.79-1.48-1.76-1.65-2.06-.17-.3-.02-.46.13-.6.13-.14.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.03-.52-.07-.15-.67-1.61-.92-2.2-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48s1.07 2.88 1.21 3.07c.15.2 2.1 3.2 5.08 4.49.71.31 1.26.49 1.7.63.71.22 1.36.2 1.87.12.57-.09 1.76-.72 2.01-1.41.25-.7.25-1.29.17-1.41-.07-.13-.27-.2-.57-.35M12.05 21.79a9.87 9.87 0 0 1-5.03-1.38l-.36-.21-3.74.98 1-3.65-.24-.37a9.86 9.86 0 0 1-1.51-5.26c0-5.45 4.44-9.88 9.89-9.88 2.64 0 5.12 1.03 6.99 2.9a9.82 9.82 0 0 1 2.89 6.99c0 5.45-4.44 9.89-9.89 9.89m8.41-18.3A11.82 11.82 0 0 0 12.05 0C5.5 0 .16 5.34.16 11.89c0 2.1.55 4.14 1.59 5.95L.06 24l6.3-1.65a11.88 11.88 0 0 0 5.68 1.45h.01c6.55 0 11.89-5.34 11.89-11.89 0-3.18-1.24-6.16-3.48-8.41z"/></svg>'
BACK_SVG = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M14 8H3M7 4 3 8l4 4"/></svg>'

def esc(s): return html.escape(s, quote=True)
def strip(h): return re.sub(r"<[^>]+>", " ", h)
def read_min(p): return max(3, math.ceil(len(strip(p["body"]).split()) / 220))
for p in POSTS:
    p["dh"] = human(p["date"])
    p["read"] = read_min(p)
    p["url"] = f"/blog/{p['slug']}/"

_dims = {}
def dims(name):
    if name not in _dims:
        _dims[name] = Image.open(os.path.join(SITE, "img", name)).size
    return _dims[name]
def size_imgs(h):
    def f(m):
        tag = m.group(0)
        if " width=" in tag: return tag
        w, hh = dims(m.group(1))
        return tag[:-1] + f' width="{w}" height="{hh}">'
    return re.sub(r'<img [^>]*src="/img/([\w.-]+)"[^>]*>', f, h)

def head(title, desc, path, og_img, ldjson, og_type="website", og_alt="Bloodrose Tattoos", preload=None):
    lds = "\n".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ldjson)
    return f'''<!doctype html>
<html lang="en-IN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{BASE}{path}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="theme-color" content="#000000">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="Bloodrose Tattoos">
<meta property="og:locale" content="en_IN">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{BASE}{og_img}">
<meta property="og:image:alt" content="{esc(og_alt)}">
<meta property="og:url" content="{BASE}{path}">
<meta name="author" content="Bloodrose Tattoos">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{BASE}{og_img}">
{f'<link rel="preload" as="image" href="{preload}" fetchpriority="high">' if preload else ''}
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="192x192" href="/icon-192.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="alternate" type="application/rss+xml" title="Bloodrose Tattoos Journal" href="/blog/feed.xml">
{lds}
<!-- Google Analytics 4: paste your G-XXXXXXX tag here -->
<!-- Meta Pixel: paste your pixel code here -->
{fonts}
{SITE_CSS}
<style id="journal">{BLOG_CSS}</style>
</head>'''

def sub_bar(back, label, wa_msg):
    return f'''<div class="sub-bar"><div class="in">
    <a class="back" href="{back}">{BACK_SVG}<span>{label}</span></a>
    <a class="home-logo" href="/" aria-label="Bloodrose Tattoos home"><img class="logo-img" src="/img/logo.webp" alt="Bloodrose Tattoos"></a>
    <a class="btn wa wa-link" href="#" data-wa-city="Koregaon Park, Pune" data-wa-msg="{esc(wa_msg)}" target="_blank" rel="noopener">WhatsApp<span class="t">&nbsp;us</span></a>
  </div></div>'''

def tail():
    return f'''{FOOT}
<div class="toast" id="toast" role="status" aria-live="polite"></div>
<script>
{SITE_JS}
</script>
<script id="journal-js">{BLOG_JS}</script>
</body>
</html>
'''

PUBLISHER = {"@type": "Organization", "@id": BASE + "/#org", "name": "Bloodrose Tattoos", "url": BASE + "/", "logo": {"@type": "ImageObject", "url": BASE + "/img/logo.png"}, "sameAs": ["https://instagram.com/bloodrosetattoos"]}
STUDIOS = [{"@id": BASE + "/tattoo-studio-koregaon-park-pune/#studio"}, {"@id": BASE + "/tattoo-studio-madhapur-hyderabad/#studio"}]
STUDIO_BLOCK = """<section class="visit" aria-label="Visit Bloodrose Tattoos">
  <div class="builder-head"><div><span class="label red">Free design consult</span><h2 style="margin-top:14px">visit <span class="it">the studio.</span></h2></div><p style="max-width:40ch;color:#CFCAC2;font-weight:300">Two studios, one standard. Open daily, 12 PM to 10:30 PM.</p></div>
  <div class="visit-grid">
    <div class="v-card"><span class="label red">Pune</span><h3>Koregaon Park</h3><address>North Main Road, Ragvilas Society, Liberty Phase 2, Koregaon Park, Pune 411036</address><div class="row"><a class="btn" href="/tattoo-studio-koregaon-park-pune/">Studio page</a><a class="btn" href="https://www.google.com/maps/search/?api=1&amp;query=Bloodrose+Tattoos+Koregaon+Park+Pune" target="_blank" rel="noopener">Directions</a><a class="btn wa wa-link" href="#" data-wa-city="Koregaon Park, Pune" data-wa-msg="Hi Bloodrose Tattoos, I read your journal. Can I book a free design consult in Pune?" target="_blank" rel="noopener">WhatsApp Pune</a></div></div>
    <div class="v-card"><span class="label red">Hyderabad</span><h3>Madhapur</h3><address>Plot No 3-804, Ayyappa Society Main Road, Mega Hills, Madhapur, Hyderabad 500081, opposite Bar One, near Hitec City</address><div class="row"><a class="btn" href="/tattoo-studio-madhapur-hyderabad/">Studio page</a><a class="btn" href="https://www.google.com/maps/search/?api=1&amp;query=Bloodrose+Tattoo+Studio+Ayyappa+Society+Madhapur+Hyderabad" target="_blank" rel="noopener">Directions</a><a class="btn wa wa-link" href="#" data-wa-city="Madhapur, Hyderabad" data-wa-msg="Hi Bloodrose Tattoos, I read your journal. Can I book a free design consult in Hyderabad?" target="_blank" rel="noopener">WhatsApp Hyderabad</a></div></div>
  </div>
  <div class="svc"><span class="label">Explore our work</span><a href="/realism-tattoos/">Realism tattoos</a><a href="/colour-tattoos/">Colour tattoos</a><a href="/custom-sleeves/">Custom sleeves</a><a href="/zodiac-anime-tattoos/">Zodiac &amp; anime</a><a href="/piercings/">Piercings</a><a href="/artists/omkar/">Omkar's portfolio</a></div>
</section>"""

def card(p, extra_cls=""):
    return f'''<a class="p-card bv{extra_cls}" href="{p['url']}" data-cat="{p['cat_slug']}" data-title="{esc(p['card_title'])}" data-tags="{esc(p['tags'])}">
        <div class="ph"><img src="/img/{p['img']}.webp" alt="{esc(p['img_alt'])}" loading="lazy"></div>
        <div class="bd"><span class="label red">{esc(p['cat'])}</span><h3>{esc(p['card_title'])}</h3><p>{esc(p['excerpt'])}</p>
        <div class="meta"><span class="label"><time datetime="{p['date']}">{p['dh']}</time></span><span class="label">{p['read']} min read</span></div></div>
      </a>'''

# ---------------- Index ----------------
def build_index():
    feat = next(p for p in POSTS if p["slug"] == FEATURED)
    cats = []
    for p in POSTS:
        if (p["cat_slug"], p["cat"]) not in cats: cats.append((p["cat_slug"], p["cat"]))
    chips = '<button class="chip" type="button" data-cat="all" aria-pressed="true">All</button>' + "".join(
        f'<button class="chip" type="button" data-cat="{s}" aria-pressed="false">{esc(n)}</button>' for s, n in cats)
    topics = ""
    for s, n, d in TOPICS:
        c = sum(1 for p in POSTS if p["cat_slug"] == s)
        if s and c:
            topics += f'<button class="topic bv" type="button" data-cat="{s}"><span class="it">{c:02d}</span><b>{esc(n)}</b><p>{esc(d)}</p></button>'
        else:
            topics += f'<div class="topic bv" style="cursor:default"><span class="it" style="color:var(--mute)">soon</span><b style="color:var(--mute)">{esc(n)}</b><p>{esc(d)}</p></div>'
    ld = [
        {"@context": "https://schema.org", "@type": "Blog", "name": "Bloodrose Tattoos Journal", "url": BASE + "/blog/",
         "description": "Tattoo guides from the artists at Bloodrose Tattoos, Koregaon Park, Pune and Madhapur, Hyderabad.",
         "publisher": PUBLISHER, "inLanguage": "en-IN",
         "blogPost": [{"@type": "BlogPosting", "headline": p["card_title"], "url": BASE + p["url"], "datePublished": p["date"], "image": f"{BASE}/img/{p['img']}.jpg", "keywords": ", ".join(p["keywords"])} for p in POSTS]},
        {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": k+1, "url": BASE + p["url"], "name": p["card_title"]} for k, p in enumerate(POSTS)]},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": BASE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Journal", "item": BASE + "/blog/"}]},
    ]
    IDX_T, IDX_D = "Tattoo Blog: Pune & Hyderabad Guides | Bloodrose Tattoos", "Tattoo blog from Bloodrose Tattoos, Pune and Hyderabad: tattoo cost, aftercare, studio safety and hygiene, first tattoo advice, meanings and styles."
    check("index", IDX_T, IDX_D)
    out = head(IDX_T, IDX_D, "/blog/", "/og-image.jpg", ld)
    out += f'''
<body data-page="journal">
<div class="sub standalone" role="main" aria-labelledby="jTitle">
  {sub_bar("/", "HOME", "Hi Bloodrose Tattoos, I was reading your journal. Can I book a free design consult?")}
  <div class="wrap">
    <section class="j-hero">
      <div>
        <p class="label red kick">Tattoo blog · Pune &amp; Hyderabad</p>
        <h1 id="jTitle">the tattoo <span class="it">journal.</span></h1>
        <p class="intro-p">Straight answers from our artists on prices, aftercare, first tattoos, meanings and styles. Written in Koregaon Park and Madhapur.</p>
      </div>
      <div class="j-side">
        <div class="search"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg><input id="q" type="search" placeholder="Search: aftercare, price, pain…" aria-label="Search the journal" autocomplete="off"></div>
        <div class="j-stats"><div><b>100,000+</b><span class="label">Tattoos inked</span></div><div><b>15+</b><span class="label">Senior artists</span></div><div><b>4.9★</b><span class="label">Google rating</span></div></div>
      </div>
    </section>

    <a class="feat-post bv" href="{feat['url']}">
      <div class="ph"><img src="/img/{feat['img']}.webp" alt="{esc(feat['img_alt'])}"><span class="tag">Featured</span></div>
      <div><span class="label red">{esc(feat['cat'])} · {feat['read']} min read</span><h2>{feat['h1']}</h2><p>{esc(feat['dek'])}</p><span class="btn solid more">Read the guide →</span></div>
    </a>

    <section class="topics" aria-label="Browse by topic">{topics}</section>

    <section id="all-posts" style="scroll-margin-top:80px;padding-top:clamp(50px,7vw,90px)">
      <div class="builder-head" style="margin-bottom:0"><h2>latest <span class="it">guides.</span></h2></div>
      <div class="j-tools"><div class="chip-row" role="group" aria-label="Filter by topic">{chips}</div><span class="label j-count" id="count" aria-live="polite">{len(POSTS)} articles</span></div>
      <div class="p-grid" id="posts">
        {"".join(card(p) for p in POSTS)}
        <div class="empty-state" id="empty" hidden><b>nothing on that yet.</b>Try another word, or <button class="btn" type="button" id="clear" style="margin-top:16px;display:flex;margin-inline:auto">Show all articles</button></div>
      </div>
    </section>

    <section class="ask-band" id="ask" style="scroll-margin-top:80px">
      <div><span class="label red">Ask the artists</span><h2 style="margin-top:14px">got a <span class="it">question?</span></h2><p style="margin-top:20px;color:#CFCAC2;font-weight:300;max-width:42ch">Pain, prices, placement, cover-ups, aftercare. Send it to us on WhatsApp and we'll answer you directly. The questions we hear most become our next guides.</p></div>
      <form id="askForm" novalidate>
        <div class="field"><label for="askQ">Your question</label><textarea id="askQ" placeholder="e.g. Can I get a tattoo over a scar?"></textarea></div>
        <div class="field"><label for="askCity">Nearest studio</label><select id="askCity"><option>Koregaon Park, Pune</option><option>Madhapur, Hyderabad</option></select></div>
        <p class="err" id="askErr" hidden>Type your question first.</p>
        <div style="display:flex;flex-wrap:wrap;gap:12px"><button class="btn solid" type="submit">Write my message</button><a class="btn wa" id="askSend" href="#" target="_blank" rel="noopener" hidden>Send on WhatsApp</a></div>
        <p class="note">Your question opens in WhatsApp, ready to send.</p>
      </form>
    </section>

    <div class="sub-foot"><span class="label">Koregaon Park, Pune · Madhapur, Hyderabad</span><span class="label">Open daily · 12 PM – 10:30 PM</span></div>
  </div>
</div>
'''
    out += tail()
    return size_imgs(out)

# ---------------- Article ----------------
SHARE_ICONS = {
 "copy": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M10 14a4 4 0 0 0 5.66 0l3-3a4 4 0 0 0-5.66-5.66l-1 1"/><path d="M14 10a4 4 0 0 0-5.66 0l-3 3a4 4 0 0 0 5.66 5.66l1-1"/></svg>',
 "fb": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M13.5 22v-8h2.7l.4-3.2h-3.1V8.8c0-.9.3-1.5 1.6-1.5h1.7V4.5c-.3 0-1.3-.1-2.5-.1-2.4 0-4.1 1.5-4.1 4.2v2.3H7.5V14h2.7v8z"/></svg>',
 "x": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M17.8 3h3.1l-6.8 7.7L22 21h-6.2l-4.9-6.4L5.3 21H2.2l7.2-8.3L1.9 3h6.4l4.4 5.8zm-1.1 16.2h1.7L7.4 4.7H5.6z"/></svg>',
}
def share(p):
    url = BASE + p["url"]; t = p["card_title"]
    from urllib.parse import quote
    return f'''<div class="share">
      <a href="https://wa.me/?text={quote(t + ' ' + url)}" target="_blank" rel="noopener" aria-label="Share on WhatsApp">{WA_SVG}</a>
      <a href="https://www.facebook.com/sharer/sharer.php?u={quote(url)}" target="_blank" rel="noopener" aria-label="Share on Facebook">{SHARE_ICONS['fb']}</a>
      <a href="https://twitter.com/intent/tweet?text={quote(t)}&amp;url={quote(url)}" target="_blank" rel="noopener" aria-label="Share on X">{SHARE_ICONS['x']}</a>
      <button type="button" data-copy="{url}" aria-label="Copy link">{SHARE_ICONS['copy']}</button>
    </div>'''

def build_article(i, p):
    rest = [q for q in POSTS if q is not p]
    others = ([q for q in rest if q["cat_slug"] == p["cat_slug"]] + [q for q in rest if q["cat_slug"] != p["cat_slug"]])[:3]
    prev_p = POSTS[i-1] if i > 0 else POSTS[-1]
    next_p = POSTS[(i+1) % len(POSTS)]
    toc = "".join(f'<li><a href="#{a}">{t}</a></li>' for a, t in p["toc"])
    faq_html = "".join(f'<details{" open" if k == 0 else ""}><summary>{esc(q)}<span class="pm" aria-hidden="true"></span></summary><p>{esc(a)}</p></details>' for k, (q, a) in enumerate(p["faqs"]))
    plain_title = re.sub(r"\s*\|.*$", "", p["seo_title"])
    ld = [
        {"@context": "https://schema.org", "@type": "BlogPosting", "headline": plain_title, "description": p["meta"],
         "image": {"@type": "ImageObject", "url": f"{BASE}/img/{p['img']}.jpg", "width": dims(p['img'] + '.jpg')[0], "height": dims(p['img'] + '.jpg')[1]},
         "datePublished": p["date"], "dateModified": p["date"],
         "author": {"@type": "Organization", "@id": BASE + "/#org", "name": "Bloodrose Tattoos", "url": BASE + "/"}, "publisher": PUBLISHER,
         "mainEntityOfPage": BASE + p["url"], "articleSection": p["cat"], "inLanguage": "en-IN",
         "keywords": ", ".join(p["keywords"]), "about": STUDIOS, "isPartOf": {"@type": "Blog", "@id": BASE + "/blog/", "name": "Bloodrose Tattoos Journal"},
         "wordCount": len(strip(p["body"]).split())},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in p["faqs"]]},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": BASE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Journal", "item": BASE + "/blog/"},
            {"@type": "ListItem", "position": 3, "name": p["card_title"], "item": BASE + p["url"]}]},
    ]
    check(p["slug"], p["seo_title"], p["meta"])
    out = head(p["seo_title"], p["meta"], p["url"], f"/img/{p['img']}.jpg", ld, "article", p["img_alt"], f"/img/{p['img']}.webp")
    w, h = dims(p['img'] + '.jpg')
    out = out.replace("</head>", f'<meta property="og:image:width" content="{w}">\n<meta property="og:image:height" content="{h}">\n<meta property="article:published_time" content="{p["date"]}">\n<meta property="article:modified_time" content="{p["date"]}">\n<meta property="article:section" content="{esc(p["cat"])}">\n' + "".join(f'<meta property="article:tag" content="{esc(k)}">\n' for k in p["keywords"]) + '</head>')
    out += f'''
<body data-page="journal-article">
<div class="prog" id="prog" aria-hidden="true"></div>
<div class="sub standalone" role="main">
  {sub_bar("/blog/", "JOURNAL", "Hi Bloodrose Tattoos, I read your guide: " + p["card_title"] + ". Can I book a free design consult?")}
  <div class="wrap">
    <header class="a-head">
      <nav class="crumbs label" aria-label="Breadcrumb"><a href="/">Home</a><span>/</span><a href="/blog/">Journal</a><span>/</span><a href="/blog/#topic-{p['cat_slug']}" class="red">{esc(p['cat'])}</a></nav>
      <p class="label red kick">{p['kicker']}</p>
      <h1>{p['h1']}</h1>
      <p class="dek">{esc(p['dek'])}</p>
    </header>
    <div class="a-meta-row">
      <div class="byline"><img src="/img/logo.webp" alt=""><div><b>Bloodrose Tattoos</b><span class="label"><time datetime="{p['date']}">{p['dh']}</time> · {p['read']} min read</span></div></div>
      {share(p)}
    </div>
    <figure class="a-cover"><img src="/img/{p['img']}.webp" alt="{esc(p['img_alt'])}" fetchpriority="high" decoding="async"><figcaption><span>{p['cap'][0]}</span><span class="it">{p['cap'][1]}</span></figcaption></figure>

    <div class="a-grid">
      <aside class="toc" aria-label="On this page">
        <span class="label">On this page</span>
        <ol>{toc}</ol>
        <div class="t-cta"><span class="label">Free design consult</span><a class="btn solid" href="#" data-book>Book now</a><a class="btn wa wa-link" href="#" data-wa-city="Koregaon Park, Pune" data-wa-msg="Hi Bloodrose Tattoos, I read your guide: {esc(p['card_title'])}. Can I book a free design consult?" target="_blank" rel="noopener">WhatsApp us</a></div>
      </aside>
      <article class="prose" id="article">
        <details class="toc-m"><summary><span class="label">On this page</span><span class="label red">{len(p['toc'])} sections ▾</span></summary><ol>{toc}</ol></details>
        {p['body']}
        <section class="a-faq" id="faqs" style="scroll-margin-top:100px"><h2 style="margin-bottom:.6em">quick <span class="it">faqs.</span></h2>{faq_html}</section>
        <div class="author-box"><img src="/img/logo.webp" alt="Bloodrose Tattoos"><div><span class="label red">Written by</span><b style="display:block;color:var(--bone);font-size:20px;letter-spacing:-.02em;margin-top:6px">The Bloodrose Tattoos team</b><p>15+ senior artists across Koregaon Park, Pune and Madhapur, Hyderabad, with 100,000+ tattoos inked. Questions? <a href="#" class="wa-link" data-wa-city="Koregaon Park, Pune" data-wa-msg="Hi Bloodrose Tattoos, I have a question about your guide: {esc(p['card_title'])}" target="_blank" rel="noopener">Ask us on WhatsApp</a>.</p></div></div>
        <div class="end-share"><span class="label">Found this useful? Share it.</span>{share(p)}</div>
      </article>
    </div>

    <nav class="pn" aria-label="More articles">
      <a href="{prev_p['url']}"><span class="label">← Previous</span><b>{esc(prev_p['card_title'])}</b></a>
      <a href="{next_p['url']}"><span class="label">Next →</span><b>{esc(next_p['card_title'])}</b></a>
    </nav>

    {STUDIO_BLOCK}

    <section class="related">
      <div class="builder-head"><h2>keep <span class="it">reading.</span></h2><a class="btn" href="/blog/">All articles</a></div>
      <div class="p-grid" style="padding-bottom:0">
        {"".join(card(q) for q in others)}
        <a class="p-card ask bv" href="#" data-book><span class="label" style="color:#F2D9DD">Free design consult</span><div><h3>ready for <span class="it">yours?</span></h3><p style="margin-top:12px">Your design is drawn for you, free. Pune or Hyderabad.</p></div><span class="label" style="color:var(--bone)">Book now →</span></a>
      </div>
    </section>

    <div class="sub-foot"><span class="label">Koregaon Park, Pune · Madhapur, Hyderabad</span><span class="label">Open daily · 12 PM – 10:30 PM</span></div>
  </div>
</div>
<button class="totop" id="totop" type="button" aria-label="Back to top"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M8 13V3M4 7l4-4 4 4"/></svg></button>
'''
    out += tail()
    return size_imgs(out)

def check(name, t, d):
    flag = ("" if len(t) <= 60 else " TITLE TOO LONG") + ("" if 110 <= len(d) <= 160 else " META LENGTH")
    print(f"  {name}: title {len(t)} / meta {len(d)}{flag}")

def build_feed():
    items = "".join(f'''
  <item><title>{esc(p['card_title'])}</title><link>{BASE}{p['url']}</link><guid>{BASE}{p['url']}</guid><pubDate>{datetime.date.fromisoformat(p['date']).strftime('%a, %d %b %Y')} 12:00:00 +0530</pubDate><category>{esc(p['cat'])}</category><description>{esc(p['excerpt'])}</description></item>''' for p in POSTS)
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel>
  <title>Bloodrose Tattoos Journal</title><link>{BASE}/blog/</link>
  <description>Tattoo guides from the artists at Bloodrose Tattoos, Pune and Hyderabad.</description><language>en-in</language>{items}
</channel></rss>
'''

os.makedirs(os.path.join(SITE, "blog"), exist_ok=True)
open(os.path.join(SITE, "blog/index.html"), "w", encoding="utf-8").write(build_index())
open(os.path.join(SITE, "blog/feed.xml"), "w", encoding="utf-8").write(build_feed())
for i, p in enumerate(POSTS):
    d = os.path.join(SITE, "blog", p["slug"]); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(build_article(i, p))
print("built", 1 + len(POSTS), "pages;", ", ".join(f"{p['slug']} ({p['read']} min)" for p in POSTS))
