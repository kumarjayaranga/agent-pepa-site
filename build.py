#!/usr/bin/env python3
"""Build the Agent Pepa site from src/ into two single files.

  index.html      the standalone website (open it, or host it anywhere)
  artifact.html   the same page as a body-only fragment, for publishing as a Claude artifact

Run:  python3 build.py
"""
import base64
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE / "src"

FONTS = ("https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600"
         "&family=JetBrains+Mono:wght@500;700&family=Oxanium:wght@600;700&display=swap")
SITE = "https://pepa.kumarjayaranga.com/"
TITLE = "Agent Pepa"
DESC = ("Agent Pepa is a personal AI agent with two bodies: one lives on your PC, one in your Android phone. "
        "An animated tour of everything she can do.")


def data_uri(path, mime):
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()


def main():
    css = (SRC / "style.css").read_text(encoding="utf-8")
    js = (SRC / "app.js").read_text(encoding="utf-8")
    body = (SRC / "body.html").read_text(encoding="utf-8")
    body = body.replace("{{EMBLEM}}", data_uri(SRC / "emblem.webp", "image/webp"))

    head = (f'<title>{TITLE}</title>\n'
            f'<meta name="claude:viewport-fit-sides" content="cover">\n'
            f'<link rel="stylesheet" href="{FONTS}">\n'
            f'<style>\n{css}</style>\n')
    script = f'<script>\n{js}</script>\n'

    (HERE / "artifact.html").write_text(head + body + script, encoding="utf-8")

    full = ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
            f'<meta name="description" content="{DESC}">\n'
            '<meta name="author" content="Kumar Jayaranga">\n'
            f'<link rel="canonical" href="{SITE}">\n'
            '<meta name="theme-color" content="#1c414a">\n'
            '<meta property="og:type" content="website">\n'
            f'<meta property="og:url" content="{SITE}">\n'
            f'<meta property="og:title" content="{TITLE}">\n'
            f'<meta property="og:description" content="{DESC}">\n'
            f'<meta property="og:image" content="{SITE}og.png">\n'
            '<meta name="twitter:card" content="summary_large_image">\n'
            f'<link rel="icon" href="{data_uri(SRC / "favicon.png", "image/png")}">\n'
            '<link rel="preconnect" href="https://fonts.googleapis.com">\n'
            '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
            f'{head}</head>\n<body>\n{body}{script}</body>\n</html>\n')
    (HERE / "index.html").write_text(full, encoding="utf-8")

    for name in ("index.html", "artifact.html"):
        print(f"{name}: {(HERE / name).stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main()
