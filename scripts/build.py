"""Builds articles/*.html, articles/index.html, sitemap.xml and .github/covers.txt
from the plain text articles in content/*.txt. Run from the repository root."""
import html, json, re, glob, os, datetime, runpy

# French and Dutch homepages first
runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "build_lang.py"))

SITE = "https://aboujtat-lgtm.github.io"
OUT = "articles"
CF = """<!-- Cloudflare Web Analytics --><script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{"token": "c5356e2de72440bc8765228362207ad7"}'></script><!-- End Cloudflare Web Analytics -->"""

TABLE = """<figure class="table">
<p class="tlabel">One page for leadership</p>
<p class="tsub">Five lines, reported every month: one per step of the sequence.</p>
<table>
<thead><tr><th>Step</th><th>What to report</th><th>Warning sign</th></tr></thead>
<tbody>
<tr><td><b>1. Quality</b></td><td>Client satisfaction and effort, top accounts first</td><td class="warn">Satisfaction or effort worsens in a key account</td></tr>
<tr><td><b>2. Demand</b></td><td>Contacts removed at the source, and the owner who fixed them</td><td class="warn">The same reasons for contact come back</td></tr>
<tr><td><b>3. Maturity</b></td><td>Support types moved one stage forward</td><td class="warn">Work moved before it was mastered</td></tr>
<tr><td><b>4. Location</b></td><td>Cost to serve per client, and repeat contacts after each move</td><td class="warn">Repeat contacts rise after a move</td></tr>
<tr><td><b>5. People</b></td><td>Escalations, and first-contact resolution on complex cases</td><td class="warn">Escalations rise on complex cases</td></tr>
</tbody>
</table>
<figcaption>Cost goes down and the quality lines hold: <b>the savings are real.</b> Cost goes down and they slip: <b>correct it now, not at renewal.</b></figcaption>
</figure>"""

def parse(path):
    meta, blocks = {}, []
    head, body = open(path).read().split("\n---\n", 1)
    for l in head.splitlines():
        k, v = l.split(": ", 1); meta[k] = v.strip()
    for l in body.strip().splitlines():
        k, v = l.split(": ", 1) if ": " in l else (l.rstrip(":"), "")
        if k == "p" and v.startswith("#"): continue
        blocks.append((k, v))
    return meta, blocks

arts = [parse(p) for p in glob.glob("content/*.txt")]
arts.sort(key=lambda a: (a[0]["date"], a[0]["slug"]), reverse=True)
url2slug = {m["url"]: m["slug"] for m, _ in arts}

def localize(h):
    for u, s in url2slug.items():
        h = h.replace(f'href="{u}"', f'href="/articles/{s}.html"')
    return h

def fmt(d):
    return datetime.date.fromisoformat(d).strftime("%-d %B %Y")

def body_html(blocks):
    out, lst = [], None
    for k, v in blocks:
        if k in ("ol", "li"):
            tag = "ol" if k == "ol" else "ul"
            if lst != tag:
                if lst: out.append(f"</{lst}>")
                out.append(f"<{tag}>"); lst = tag
            out.append(f"<li>{localize(v)}</li>"); continue
        if lst: out.append(f"</{lst}>"); lst = None
        if k in ("h2", "h3"): out.append(f"<h2>{v}</h2>")
        elif k == "p": out.append(f"<p>{localize(v)}</p>")
        elif k == "img": out.append(TABLE)
    if lst: out.append(f"</{lst}>")
    return "\n".join(out)

CSS_LINKS = """<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;1,500;1,600&family=Hanken+Grotesk:wght@400;500;600&display=swap">
<link rel="stylesheet" href="/articles/article.css">"""

HEADER = """<header>
  <div class="wrap">
    <a class="wordmark" href="/">Ali Boujtat <span>· on customer excellence</span></a>
    <nav aria-label="Main">
      <ul>
        <li><a href="/#ideas">Ideas</a></li>
        <li><a href="/articles/">Articles</a></li>
        <li><a href="/#origins">Background</a></li>
        <li><a href="/#contact">Contact</a></li>
      </ul>
    </nav>
  </div>
</header>"""

FOOTER = """<footer>
  <div class="wrap"><span>© 2026 Ali Boujtat</span><span>Customer excellence · Leadership · Service operations</span></div>
</footer>"""

PERSON = {"@type": "Person", "name": "Ali Boujtat", "url": SITE + "/",
          "jobTitle": "Head of Customer Service and Customer Experience",
          "sameAs": ["https://www.linkedin.com/in/ali-boujtat-4a90586"]}

os.makedirs(OUT, exist_ok=True)
for i, (m, blocks) in enumerate(arts):
    s = m["slug"]; t = m["title"]; desc = m["summary"]
    page = f"{SITE}/articles/{s}.html"; img = f"{SITE}/articles/img/{s}.jpg"
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": t, "description": desc,
          "datePublished": m["date"], "dateModified": m["date"], "author": PERSON,
          "image": img, "mainEntityOfPage": page, "inLanguage": "en", "keywords": m["keywords"]}
    others = [a for a in arts if a[0]["slug"] != s]
    more = "\n".join(f'<li><a href="/articles/{o["slug"]}.html"><span class="d">{fmt(o["date"])}</span>{html.escape(o["title"])}</a></li>' for o, _ in others)
    doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{html.escape(t)} | Ali Boujtat</title>
<meta name="description" content="{html.escape(desc)}">
<meta name="author" content="Ali Boujtat">
<link rel="canonical" href="{page}">
<meta property="og:site_name" content="Ali Boujtat">
<meta property="og:type" content="article">
<meta property="og:url" content="{page}">
<meta property="og:title" content="{html.escape(t)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:image" content="{img}">
<meta property="article:published_time" content="{m['date']}">
<meta property="article:author" content="Ali Boujtat">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
{CSS_LINKS}
</head>
<body>

{HEADER}

<main>
  <article class="wrap art">
    <div class="art-head">
      <div class="label"><a href="/articles/">Articles</a> · {fmt(m['date'])}</div>
      <h1>{html.escape(t)}</h1>
      <p class="lede">{html.escape(desc)}</p>
      <div class="by">By <a href="/">Ali Boujtat</a>, customer service and customer experience leader, Brussels</div>
    </div>
    <img class="cover" src="/articles/img/{s}.jpg" alt="Cover image for the article {html.escape(t)}" width="1280" height="720">
    <div class="prose">
{body_html(blocks)}
    </div>
    <div class="art-foot">
      <a class="btn" href="{m['url']}" target="_blank" rel="noopener">Join the discussion on LinkedIn ↗</a>
      <a class="btn" href="/#contact">Contact Ali</a>
    </div>
  </article>

  <section class="more">
    <div class="wrap">
      <div class="label">More articles</div>
      <ul class="list">
{more}
      </ul>
    </div>
  </section>
</main>

{FOOTER}

{CF}
</body>
</html>
"""
    open(f"{OUT}/{s}.html", "w").write(doc)

# articles index
items = "\n".join(f'<li><a href="/articles/{m["slug"]}.html"><span class="d">{fmt(m["date"])}</span><b>{html.escape(m["title"])}</b><span class="s">{html.escape(m["summary"])}</span></a></li>' for m, _ in arts)
ldl = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Articles by Ali Boujtat", "url": SITE + "/articles/",
       "author": PERSON, "hasPart": [{"@type": "Article", "headline": m["title"], "url": f'{SITE}/articles/{m["slug"]}.html', "datePublished": m["date"]} for m, _ in arts]}
idx = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Articles on customer service and customer experience | Ali Boujtat</title>
<meta name="description" content="Articles by Ali Boujtat on customer service, customer experience and service operations: cost and quality, offshoring and the support maturity model, AI and the front line, TQM.">
<meta name="author" content="Ali Boujtat">
<link rel="canonical" href="{SITE}/articles/">
<meta property="og:site_name" content="Ali Boujtat">
<meta property="og:type" content="website">
<meta property="og:url" content="{SITE}/articles/">
<meta property="og:title" content="Articles by Ali Boujtat">
<meta property="og:image" content="{SITE}/og-image.jpg">
<script type="application/ld+json">{json.dumps(ldl, ensure_ascii=False)}</script>
{CSS_LINKS}
</head>
<body>

{HEADER}

<main>
  <div class="wrap art">
    <div class="art-head">
      <div class="label">Writing</div>
      <h1>Articles on customer service <em>and customer experience</em></h1>
      <p class="lede">A running series on how service organisations grow, cut cost without cutting quality, and keep the client at the centre. Each article builds on the ones before it.</p>
    </div>
    <ul class="list big-list">
{items}
    </ul>
  </div>
</main>

{FOOTER}

{CF}
</body>
</html>
"""
open(f"{OUT}/index.html", "w").write(idx)

open(".github/covers.txt", "w").write("\n".join(f'{m["slug"]} {m["cover"]}' for m, _ in arts) + "\n")

pages = [("/", datetime.date.today().isoformat()), ("/fr/", datetime.date.today().isoformat()), ("/nl/", datetime.date.today().isoformat()), ("/articles/", datetime.date.today().isoformat())] + [(f"/articles/{m['slug']}.html", m["date"]) for m, _ in arts]
open("sitemap.xml", "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{SITE}{p}</loc><lastmod>{d}</lastmod></url>\n" for p, d in pages) + "</urlset>\n")
print([m["slug"] for m, _ in arts])
