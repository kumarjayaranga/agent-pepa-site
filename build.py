#!/usr/bin/env python3
"""Build the Agent Pepa site from src/ into single files.

  index.html      the standalone website (this is what gets served), with the SEO head
  robots.txt, sitemap.xml   for search engines
  artifact.html   the same page as a body-only fragment, for publishing as a Claude artifact

Run:  python3 build.py
"""
import base64
import datetime
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE / "src"

FONTS = ("https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600"
         "&family=JetBrains+Mono:wght@500;700&family=Oxanium:wght@600;700&display=swap")

SITE = "https://pepa.kumarjayaranga.com/"
NAME = "Agent Pepa"
AUTHOR = "Kumar Jayaranga"
AUTHOR_URL = "https://kumarjayaranga.com"
# the author's public profiles, as listed on his own site
AUTHOR_PROFILES = [
    "https://github.com/kumarjayaranga",
    "https://www.youtube.com/@kumarjayaranga",
    "https://www.tiktok.com/@kumarjayaranga",
    "https://www.instagram.com/kumarjayaranga",
    "https://www.facebook.com/KumarJayaranga",
    "https://www.linkedin.com/in/kumarjayaranga",
    "https://x.com/kumarjayaranga",
]
REPO_PC = "https://github.com/kumarjayaranga/Agent-Pepa"
REPO_PHONE = "https://github.com/kumarjayaranga/agent-pepa-mobile"
REPO_SITE = "https://github.com/kumarjayaranga/agent-pepa-site"

# what search results show (title about 60 characters, description under 160)
SEO_TITLE = f"{NAME}: personal AI agent for PC and Android | {AUTHOR}"
SEO_DESC = (f"{NAME} is an open-source personal AI agent by {AUTHOR}. She runs on your PC and inside "
            "your Android phone, and shows every step of her work live.")
SHARE_TITLE = f"{NAME}: one AI agent, two bodies"
KEYWORDS = (f"{NAME}, {NAME} Mobile, {AUTHOR}, personal AI agent, open source AI agent, Claude Code agent, "
            "Android AI agent, AI phone agent, Telegram AI assistant, WhatsApp AI assistant, AI control room")
IMAGE_ALT = f"{NAME}: the Control Room map on a PC beside a phone with numbered buttons"


def data_uri(path, mime):
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()


def structured_data():
    """schema.org data: the site, its author, and the two programs it describes."""
    person = {"@id": AUTHOR_URL + "/#person"}
    app = lambda name, os_, desc, repo, anchor, extra=None: {
        "@type": "SoftwareApplication", "name": name, "description": desc,
        "applicationCategory": "UtilitiesApplication", "operatingSystem": os_,
        "url": SITE + anchor, "downloadUrl": repo, "isAccessibleForFree": True,
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
        "author": person, "creator": person, **(extra or {}),
    }
    graph = [
        {"@type": "Person", "@id": AUTHOR_URL + "/#person", "name": AUTHOR, "url": AUTHOR_URL,
         "sameAs": AUTHOR_PROFILES},
        {"@type": "WebSite", "@id": SITE + "#website", "url": SITE, "name": NAME, "description": SEO_DESC,
         "inLanguage": "en", "author": person, "publisher": person, "copyrightHolder": person,
         "copyrightYear": 2026, "license": REPO_SITE + "/blob/main/LICENSE"},
        {"@type": "WebPage", "@id": SITE + "#page", "url": SITE, "name": SEO_TITLE, "description": SEO_DESC,
         "isPartOf": {"@id": SITE + "#website"}, "about": {"@id": SITE + "#agent-pepa"}, "author": person,
         "primaryImageOfPage": {"@type": "ImageObject", "url": SITE + "og.png", "width": 1200, "height": 630}},
        {**app(NAME, "Linux, Windows (WSL2)",
               "A personal AI agent that lives on your own PC. You message her on Telegram, WhatsApp or a "
               "control room in the browser, and watch every helper and step of her work live.",
               REPO_PC, "#pc"), "@id": SITE + "#agent-pepa"},
        {**app(NAME + " Mobile", "Android 14",
               "A personal AI agent that lives inside an Android phone. She reads the screen as a numbered "
               "list, taps, types and talks, with no root.",
               REPO_PHONE, "#phone", {"license": "https://opensource.org/licenses/MIT"}),
         "@id": SITE + "#agent-pepa-mobile"},
    ]
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=1)


def main():
    css = (SRC / "style.css").read_text(encoding="utf-8")
    js = (SRC / "app.js").read_text(encoding="utf-8")
    body = (SRC / "body.html").read_text(encoding="utf-8")
    body = body.replace("{{EMBLEM}}", data_uri(SRC / "emblem.webp", "image/webp"))

    common = f'<link rel="stylesheet" href="{FONTS}">\n<style>\n{css}</style>\n'
    script = f'<script>\n{js}</script>\n'

    # the artifact: a short name as its title, no SEO head (it is a private preview)
    (HERE / "artifact.html").write_text(
        f'<title>{NAME}</title>\n<meta name="claude:viewport-fit-sides" content="cover">\n' + common + body + script,
        encoding="utf-8")

    seo = "\n".join([
        f'<title>{SEO_TITLE}</title>',
        f'<meta name="description" content="{SEO_DESC}">',
        f'<meta name="author" content="{AUTHOR}">',
        f'<meta name="keywords" content="{KEYWORDS}">',
        '<meta name="robots" content="index, follow, max-image-preview:large">',
        f'<link rel="canonical" href="{SITE}">',
        f'<link rel="author" href="{AUTHOR_URL}">',
        '<link rel="me" href="https://github.com/kumarjayaranga">',
        '<meta name="theme-color" content="#1c414a">',
        '<meta property="og:type" content="website">',
        f'<meta property="og:site_name" content="{NAME}">',
        '<meta property="og:locale" content="en_US">',
        f'<meta property="og:url" content="{SITE}">',
        f'<meta property="og:title" content="{SHARE_TITLE}">',
        f'<meta property="og:description" content="{SEO_DESC}">',
        f'<meta property="og:image" content="{SITE}og.png">',
        '<meta property="og:image:width" content="1200">',
        '<meta property="og:image:height" content="630">',
        f'<meta property="og:image:alt" content="{IMAGE_ALT}">',
        '<meta name="twitter:card" content="summary_large_image">',
        '<meta name="twitter:creator" content="@kumarjayaranga">',
        f'<meta name="twitter:title" content="{SHARE_TITLE}">',
        f'<meta name="twitter:description" content="{SEO_DESC}">',
        f'<meta name="twitter:image" content="{SITE}og.png">',
        f'<meta name="twitter:image:alt" content="{IMAGE_ALT}">',
        f'<link rel="icon" href="{data_uri(SRC / "favicon.png", "image/png")}">',
        '<link rel="preconnect" href="https://fonts.googleapis.com">',
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>',
        f'<script type="application/ld+json">\n{structured_data()}\n</script>',
    ]) + "\n"
    full = ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
            f'{seo}{common}</head>\n<body>\n{body}{script}</body>\n</html>\n')
    (HERE / "index.html").write_text(full, encoding="utf-8")

    today = datetime.date.today().isoformat()
    (HERE / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n", encoding="utf-8")
    (HERE / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f'  <url><loc>{SITE}</loc><lastmod>{today}</lastmod></url>\n'
        '</urlset>\n', encoding="utf-8")

    for name in ("index.html", "artifact.html"):
        print(f"{name}: {(HERE / name).stat().st_size / 1024:.0f} KB")
    print(f"title ({len(SEO_TITLE)} chars): {SEO_TITLE}")
    print(f"description ({len(SEO_DESC)} chars): {SEO_DESC}")


if __name__ == "__main__":
    main()
