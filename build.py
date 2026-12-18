"""Generate the portfolio (English at /, Portuguese at /pt/) from data/portfolio.json.

Run:  python build.py
No dependencies. The HTML it writes is committed, so GitHub Pages serves it as is.
"""

from __future__ import annotations

import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = json.loads((ROOT / "data" / "portfolio.json").read_text(encoding="utf-8"))
BASE = DATA["base_url"]
PATHS = {"en": "/", "pt": "/pt/"}
SEARCH_ICON = (
    '<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5" '
    'fill="none" stroke="currentColor" stroke-width="2"/><path d="M15.5 15.5 21 21" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round"/></svg>'
)


def ink_for(color: str) -> str:
    """White or dark text, whichever reads better on the given background."""
    r, g, b = (int(color[i : i + 2], 16) / 255 for i in (1, 3, 5))
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in (r, g, b)]
    luminance = 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]
    return "#0d1424" if luminance > 0.35 else "#ffffff"


def img(slug: str, kind: str, alt: str, width: int, height: int, lazy: bool = True) -> str:
    loading = ' loading="lazy" decoding="async"' if lazy else ""
    return (
        f'<img src="/assets/img/projects/{slug}-{kind}.webp" width="{width}" height="{height}" '
        f'alt="{escape(alt)}"{loading}>'
    )


def result(project: dict, lang: str, ui: dict) -> str:
    text = project[lang]
    featured = project.get("featured", False)
    live = bool(project["url"]) and not project.get("not_live")
    color = project["color"]
    title = escape(text["title"])
    if live:
        title = f'<a href="{escape(project["url"])}" rel="noopener">{title}</a>'
    tags = "".join(f"<li>{escape(tag)}</li>" for tag in text["tags"])

    actions = []
    if project.get("not_live"):
        actions.append(f'<span class="result__state">{escape(ui["not_live"])}</span>')
    elif project["kind"] == "code":
        actions.append(f'<a href="{escape(project["url"])}" rel="noopener">{escape(ui["repo"])}</a>')
        if project.get("live"):
            actions.append(f'<a href="{escape(project["live"])}" rel="noopener">{escape(ui["live"])}</a>')
        if project.get("preview"):
            actions.append(f'<a href="{escape(project["preview"])}" rel="noopener">{escape(ui["preview"])}</a>')
    elif featured:
        actions.append(f'<a href="{escape(project["url"])}" rel="noopener">{escape(ui["visit"])}</a>')
    actions_html = f'<p class="result__actions">{"".join(actions)}</p>' if actions else ""

    media = ""
    thumb = ""
    if featured:
        shots = [img(project["slug"], "desktop", f'{project["name"]}: desktop', 1280, 844)]
        if "mobile" in project.get("images", []):
            shots.append(img(project["slug"], "mobile", f'{project["name"]}: mobile', 560, 1213))
        classes = "result__media result__media--pair" if len(shots) == 2 else "result__media"
        media = f'<figure class="{classes}">{"".join(shots)}</figure>'
    else:
        thumb = f'<div class="result__thumb">{img(project["slug"], "thumb", "", 400, 264)}</div>'

    label = f'<span class="result__label">{escape(ui["featured_label"])}</span>' if featured and project["kind"] == "site" else ""
    return f"""
<article class="result{' result--featured' if featured else ''}" data-kind="{project['kind']}">
  <div class="result__text">
    <p class="result__source"><span class="fav" style="--c:{color};--i:{ink_for(color)}" aria-hidden="true">{escape(project['name'][0])}</span><span class="result__site">{escape(project['name'])}</span><span class="result__url">{escape(project['crumb'])}</span>{label}</p>
    <h3 class="result__title">{title}</h3>
    <p class="result__snippet">{text['snippet']}</p>
    <ul class="result__tags">{tags}</ul>
    {actions_html}
  </div>
  {thumb}{media}
</article>"""


def json_ld(lang: str, ui: dict) -> str:
    person = DATA["person"]
    graph = [
        {
            "@type": "Person",
            "@id": f"{BASE}/#person",
            "name": person["name"],
            "jobTitle": ui["role"],
            "url": f"{BASE}/",
            "image": f"{BASE}/assets/img/gabriel-trovo.webp",
            "sameAs": [person["github"], person["linkedin"], person["gitlab"]],
            "address": {
                "@type": "PostalAddress",
                "addressLocality": person["locality"],
                "addressRegion": person["region"],
                "addressCountry": person["country"],
            },
            "knowsAbout": ["Technical SEO", "Structured data", "Python", "Web development", "AI automation"],
        },
        {
            "@type": "WebSite",
            "@id": f"{BASE}/#site",
            "url": f"{BASE}/",
            "name": person["name"],
            "inLanguage": ["en", "pt-BR"],
            "author": {"@id": f"{BASE}/#person"},
        },
        {
            "@type": "FAQPage",
            "inLanguage": ui["lang"],
            "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                for q, a in DATA["paa"][lang]
            ],
        },
    ]
    payload = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)
    return '<script type="application/ld+json">' + payload.replace("</", "<\\/") + "</script>"


def page(lang: str) -> str:
    ui = DATA["text"][lang]
    person = DATA["person"]
    other = "pt" if lang == "en" else "en"
    canonical = BASE + PATHS[lang]
    projects = DATA["projects"]

    featured_sites = [p for p in projects if p["kind"] == "site" and p.get("featured")]
    more_sites = [p for p in projects if p["kind"] == "site" and not p.get("featured")]
    code = [p for p in projects if p["kind"] == "code"]

    def group(kind: str, heading: str, items: list[dict], anchor: str) -> str:
        body = "".join(result(item, lang, ui) for item in items)
        return f'<section class="group" data-group="{kind}" aria-labelledby="{anchor}"><h2 id="{anchor}">{escape(heading)}</h2>{body}</section>'

    paa = "".join(
        f"<details><summary>{escape(q)}</summary><p>{escape(a)}</p></details>" for q, a in DATA["paa"][lang]
    )
    facts = "".join(f"<dt>{escape(k)}</dt><dd>{escape(v)}</dd>" for k, v in ui["panel"]["facts"])
    tabs = "".join(
        f'<button type="button" data-filter="{key}" aria-pressed="{"true" if key == "all" else "false"}">{escape(label)}</button>'
        for key, label in ui["tabs"].items()
    )
    more_heading = {"en": "More live sites", "pt": "Mais sites no ar"}[lang]
    filter_label = {"en": "Filter results", "pt": "Filtrar resultados"}[lang]

    return f"""<!doctype html>
<html lang="{ui['lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(ui['title'])}</title>
<meta name="description" content="{escape(ui['description'])}">
<link rel="canonical" href="{canonical}">
<link rel="alternate" hreflang="en" href="{BASE}/">
<link rel="alternate" hreflang="pt-BR" href="{BASE}/pt/">
<link rel="alternate" hreflang="x-default" href="{BASE}/">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="author" content="{escape(person['name'])}">
<meta name="theme-color" content="#f1f3f8">
<meta property="og:type" content="profile">
<meta property="og:title" content="{escape(ui['title'])}">
<meta property="og:description" content="{escape(ui['description'])}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{BASE}/assets/img/og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="{ui['lang'].replace('-', '_') if '-' in ui['lang'] else 'en_US'}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preload" href="/assets/fonts/bricolage-grotesque-var.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css">
{json_ld(lang, ui)}
</head>
<body>
<a class="skip" href="#results">{escape(ui['skip'])}</a>
<header class="top">
  <div class="top__row">
    <h1 class="wordmark">{escape(person['name'])}</h1>
    <a class="lang" href="{PATHS[other]}" hreflang="{DATA['text'][other]['lang']}" lang="{DATA['text'][other]['lang']}">{escape(ui['other_lang'])}</a>
  </div>
  <p class="query" aria-label="{escape(ui['query'])}">{SEARCH_ICON}<span class="query__text" data-typed aria-hidden="true">{escape(ui['query'])}</span><span class="query__caret" aria-hidden="true"></span></p>
  <div class="tabs" role="group" aria-label="{filter_label}">{tabs}</div>
  <p class="stats">{escape(ui['stats'])}</p>
</header>
<div class="layout">
<main id="results">
{group('site', ui['sites_heading'], featured_sites, 'sites')}
{group('code', ui['code_heading'], code, 'code')}
<section class="paa" aria-labelledby="paa"><h2 id="paa">{escape(ui['paa_heading'])}</h2>{paa}</section>
{group('site', more_heading, more_sites, 'more-sites')}
<p class="note">{escape(ui['brand_note'])}</p>
</main>
<aside class="panel" aria-label="{escape(person['name'])}">
  <img src="/assets/img/gabriel-trovo.webp" width="480" height="480" alt="{escape(person['name'])}">
  <div class="panel__body">
    <h2>{escape(person['name'])}</h2>
    <p class="panel__role">{escape(ui['role'])}</p>
    <p>{escape(ui['panel']['summary'])}</p>
    <dl>{facts}</dl>
    <p class="panel__links"><a href="{person['linkedin']}" rel="me noopener">LinkedIn</a><a href="{person['github']}" rel="me noopener">GitHub</a><a href="{person['gitlab']}" rel="me noopener">GitLab</a></p>
  </div>
</aside>
</div>
<footer class="foot">
  <p>{escape(ui['footer'])} <a href="{person['github']}/gabriel-trovo.github.io" rel="noopener">{escape(ui['source'])}</a></p>
</footer>
<script src="/assets/site.js" defer></script>
</body>
</html>
"""


def main() -> None:
    (ROOT / "index.html").write_text(page("en"), encoding="utf-8")
    (ROOT / "pt").mkdir(exist_ok=True)
    (ROOT / "pt" / "index.html").write_text(page("pt"), encoding="utf-8")
    urls = "".join(
        f"  <url><loc>{BASE}{path}</loc><lastmod>{DATA['updated']}</lastmod></url>\n" for path in PATHS.values()
    )
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{urls}</urlset>\n",
        encoding="utf-8",
    )
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n", encoding="utf-8")
    print("Wrote index.html, pt/index.html, sitemap.xml and robots.txt")


if __name__ == "__main__":
    main()
