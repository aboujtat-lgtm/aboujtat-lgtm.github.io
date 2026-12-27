"""Builds the French and Dutch homepages (fr/index.html, nl/index.html) from index.html,
using the translations in scripts/tr.py, and adds the language switch and hreflang links
to all three versions. Run from the repository root."""
import re, html, sys, os
sys.dont_write_bytecode = True
import shutil
shutil.rmtree(os.path.join(os.path.dirname(os.path.abspath(__file__)), "__pycache__"), ignore_errors=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tr import T, LIT

SITE = "https://aboujtat-lgtm.github.io"
REPO = "."
src = open(f"{REPO}/index.html", encoding="utf-8").read()
for a, b in [
    ("Open to Head of Customer Service, VP Customer Experience and Chief Customer Officer roles, in Belgium, Luxembourg and internationally. Permanent, interim or advisory.",
     "Customer service · Customer experience · Service operations · Payments and banking"),
    ("Today I'm back in Belgium, looking to bring this to an organisation that takes its customers seriously, as a leader, an advisor or a consultant. The vision matters more to me than the contract.",
     "Today I'm back in Belgium, writing about customer excellence and sharing what these years taught me with leaders who take their customers seriously."),
    ("For a leadership role, an advisory mission, or simply a conversation about customer excellence.",
     "For an exchange on customer excellence, service operations or anything you have read here.")]:
    src = src.replace(a, b)

# 1. New post added to the English page (all languages share it)
NEWPOST_EN = '''const ARTICLES = [
  { type: "Post", title: "\\"Where is my stuff?\\" Silence comes back as work", date: "2026-12-17",
    summary: "Clients rarely quote a ticket number when they are worried, so one unanswered question becomes five tickets. Part of what we call demand is our own silence coming back to us as work.",
    url: "https://www.linkedin.com/feed/update/urn:li:activity:7539372693473878016/", tags: ["Customer experience", "Service operations"] },'''
if "7539372693473878016" not in src:
    src = src.replace("const ARTICLES = [", NEWPOST_EN, 1)
POST_SUMMARY = ('summary: "Clients rarely quote a ticket number when they are worried, so one unanswered question becomes five tickets. Part of what we call demand is our own silence coming back to us as work."',
  'summary: "Quand ils s\'inquiètent, les clients citent rarement un numéro de ticket, et une seule question sans réponse devient cinq tickets. Une partie de ce que nous appelons la demande, c\'est notre propre silence qui nous revient sous forme de travail."',
  'summary: "Bezorgde klanten vermelden zelden een ticketnummer, dus één onbeantwoorde vraag wordt vijf tickets. Een deel van wat we vraag noemen, is onze eigen stilte die als werk terugkomt."')

# 2. Language switch + hreflang (added to every version)
LANG_CSS = ".wordmark { white-space: nowrap; }\nnav ul { gap: 20px; }\n.lang { display: flex; gap: 12px; margin-left: 24px; }\n.lang a { color: var(--muted); text-decoration: none; font-size: 11px; letter-spacing: .14em; font-weight: 600; }\n.lang a:hover, .lang a[aria-current] { color: var(--gold); }\n@media (max-width: 1240px) { .wordmark span { display: none; } }\n@media (max-width: 1060px) { nav ul { gap: 14px; } nav a { font-size: 11px; letter-spacing: .1em; } .lang { margin-left: 16px; } }\n"
# Typography: curly apostrophes, French non-breaking spaces, short tag lists kept whole
NB = "\u202f"; NBSP = "\u00a0"
def keep_items(t):
    parts = t.split(" · ")
    if len(parts) > 1 and all(len(x) <= 26 for x in parts):
        return " · ".join(x.replace(" ", NBSP) for x in parts)
    return t
def typo(t, lang, quotes=True):
    t = re.sub(r"(?<=\w)'(?=\w)", "’", t)
    t = t.replace(" → ", NBSP + "→ ")
    if lang == "fr":
        t = re.sub(r" ([:;?!»])", NB + r"\1", t)
        t = t.replace("« ", "«" + NB)
        t = re.sub(r"(\d) (?=\d{3}\b)", r"\1" + NB, t)
        t = re.sub(r"(\d) (%|h\b|M\$|K\$|M AED)", r"\1" + NB + r"\2", t)
    if lang == "nl" and quotes:
        t = re.sub(r'"([^"]+)"', r"“\1”", t)
    return keep_items(t) if quotes else t
TYPO_CSS = "/* typography */\np, li, blockquote { text-wrap: pretty; }\n.sc span { overflow-wrap: break-word; hyphens: auto; -webkit-hyphens: auto; hyphenate-limit-chars: 10 4 4; }\n@media (max-width: 600px) { html:lang(fr) p, html:lang(nl) p { hyphens: auto; -webkit-hyphens: auto; hyphenate-limit-chars: 10 4 4; } }\n"
def lang_switch(cur):
    out = []
    for code, href in (("en", "/"), ("fr", "/fr/"), ("nl", "/nl/")):
        cur_attr = ' aria-current="page"' if code == cur else ""
        out.append(f'<a href="{href}" hreflang="{code}" lang="{code}"{cur_attr}>{code.upper()}</a>')
    label = {"en": "Language", "fr": "Langue", "nl": "Taal"}[cur]
    return f'\n    <div class="lang" role="navigation" aria-label="{label}">' + "".join(out) + "</div>"
HREFLANG = (f'<link rel="alternate" hreflang="en" href="{SITE}/">\n'
            f'<link rel="alternate" hreflang="fr" href="{SITE}/fr/">\n'
            f'<link rel="alternate" hreflang="nl" href="{SITE}/nl/">\n'
            f'<link rel="alternate" hreflang="x-default" href="{SITE}/">\n')

def common(doc, cur):
    if 'hreflang="x-default"' not in doc:
        doc = doc.replace('<link rel="canonical"', HREFLANG + '<link rel="canonical"', 1)
    if ".lang {" not in doc:
        doc = doc.replace("nav a:hover { color: var(--gold); }\n", "nav a:hover { color: var(--gold); }\n" + LANG_CSS, 1)
    if 'class="lang"' not in doc:
        doc = doc.replace("    </nav>\n  </div>\n</header>", "    </nav>" + lang_switch(cur) + "\n  </div>\n</header>", 1)
    if "/* typography */" not in doc:
        doc = doc.replace("nav a:hover { color: var(--gold); }\n", "nav a:hover { color: var(--gold); }\n" + TYPO_CSS, 1)
    return doc

def en_text(doc):
    parts = re.split(r'(<!--.*?-->|<[^>]+>)', doc, flags=re.S)
    skip = 0
    for k, p in enumerate(parts):
        if p.startswith("<"):
            m = re.match(r'<\s*(/?)\s*(script|style)\b', p, flags=re.I)
            if m: skip += -1 if m.group(1) else 1
            continue
        if not skip and p.strip():
            parts[k] = typo(p, "en")
    return "".join(parts)

en = common(en_text(src), "en")
open(f"{REPO}/index.html", "w", encoding="utf-8").write(en)

# 3. Translate text nodes in document order (same order as strings.txt)
ATTRS = ("alt", "content", "aria-label", "title", "placeholder")
def translate(doc, li, code=None):
    parts = re.split(r'(<!--.*?-->|<[^>]+>)', doc, flags=re.S)
    n = 0; skip = 0; out = []
    for p in parts:
        if p.startswith("<!--"):
            out.append(p); continue
        if p.startswith("<"):
            m = re.match(r'<\s*(/?)\s*([a-zA-Z0-9]+)', p)
            if m:
                tag = m.group(2).lower()
                if tag in ("script", "style"):
                    skip += -1 if m.group(1) else 1
                if not m.group(1):
                    attrs = dict((k.lower(), html.unescape(v)) for k, _, v in re.findall(r'([a-zA-Z\-:]+)\s*=\s*(["\'])(.*?)\2', p, flags=re.S))
                    for k in ATTRS:
                        d = attrs.get(k)
                        if d and len(d) > 3 and not d.startswith(('http', 'width', '#', 'summary', 'website', 'en', 'article', 'Ali Boujtat')):
                            n += 1
                            if n in T:
                                p = re.sub(r'(\b%s\s*=\s*")[^"]*(")' % re.escape(k), lambda mm: mm.group(1) + html.escape(typo(T[n][li], code), quote=True) + mm.group(2), p, count=1)
            out.append(p); continue
        if skip or not p.strip():
            out.append(p); continue
        n += 1
        if n in T:
            st = p.strip(); i = p.index(st[0]); j = len(p.rstrip())
            p = p[:i] + html.escape(typo(T[n][li], code), quote=False) + p[j:]
        out.append(p)
    return "".join(out), n

base = re.sub(r'\n    <div class="lang"[^\n]*</div>', '', src)
for li, code in ((0, "fr"), (1, "nl")):
    doc, n = translate(base, li, code)
    assert n == 324, n
    for e, *tr in LIT + [POST_SUMMARY, ('content="Ali Boujtat on customer excellence"', 'content="Ali Boujtat sur l\'excellence client"', 'content="Ali Boujtat over klantexcellentie"')]:
        assert doc.count(e) >= 1, e[:60]
        doc = doc.replace(e, typo(tr[li], code, quotes=False) if e.startswith(('summary:', 'topic:')) else tr[li])
    doc = doc.replace(f'<link rel="canonical" href="{SITE}/">', f'<link rel="canonical" href="{SITE}/{code}/">')
    doc = doc.replace(f'<meta property="og:url" content="{SITE}/">', f'<meta property="og:url" content="{SITE}/{code}/">')
    doc = doc.replace('<meta property="og:type" content="website">', f'<meta property="og:type" content="website">\n<meta property="og:locale" content="{ {"fr":"fr_BE","nl":"nl_BE"}[code] }">')
    doc = common(doc, code)
    os.makedirs(f"{REPO}/{code}", exist_ok=True)
    open(f"{REPO}/{code}/index.html", "w", encoding="utf-8").write(doc)
    print(code, len(doc))

# 4. Old fr.html / nl.html stubs now point to the new pages
for code in ("fr", "nl"):
    open(f"{REPO}/{code}.html", "w", encoding="utf-8").write(f'''<!doctype html>
<html lang="{code}">
<head>
<meta charset="utf-8">
<title>Ali Boujtat</title>
<meta name="robots" content="noindex">
<link rel="canonical" href="{SITE}/{code}/">
<meta http-equiv="refresh" content="0; url=/{code}/">
<script>location.replace("/{code}/"+location.hash)</script>
</head>
<body><a href="/{code}/">Ali Boujtat</a></body>
</html>
''')
