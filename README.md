# gabriel-trovo.github.io

Source of my portfolio: **https://gabriel-trovo.github.io** (English) and **https://gabriel-trovo.github.io/pt/** (Português).

The page is laid out like a search results page, because that is where my work ends up: each project is a result with its URL, title and snippet, the questions a recruiter would ask sit under "People also ask", and the panel on the right is the short version of who I am.

## How it is built

One JSON file holds every project and both languages. A short Python script turns it into the two pages, the sitemap and `robots.txt`.

```bash
python build.py
```

No dependencies and no build step on the server. The generated HTML is committed, so GitHub Pages serves it as is.

```
data/portfolio.json   projects, copy in English and Portuguese
build.py              writes index.html, pt/index.html, sitemap.xml, robots.txt
assets/site.css       one stylesheet
assets/site.js        result filter and the typed query, about 40 lines
assets/fonts/         Bricolage Grotesque variable, self-hosted (OFL)
assets/img/           screenshots in WebP
```

## SEO details

- `hreflang` pairs for English and Brazilian Portuguese, with `x-default`, and a self-referencing canonical on each
- JSON-LD for `Person`, `WebSite` and `FAQPage`
- One self-hosted variable font, preloaded; no third-party scripts, cookies or trackers
- Every image has explicit dimensions and lazy loading below the first screen
- Content is in the HTML; JavaScript only filters and animates

## Notes

Screenshots show sites as they were on 11 December 2026. Brand names belong to their owners; the sites are independent broker sites, not the operators' official sites. Performance data belongs to the businesses behind them and is not published here.

© Gabriel Trovó. Text and images: all rights reserved.
