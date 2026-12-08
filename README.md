# Agent Pepa: the website

The animated site for **Agent Pepa**, an open-source personal AI agent by
[Kumar Jayaranga](https://kumarjayaranga.com). She has two bodies: one that lives on your PC
([Agent-Pepa](https://github.com/kumarjayaranga/Agent-Pepa)) and one that lives in an Android phone
([agent-pepa-mobile](https://github.com/kumarjayaranga/agent-pepa-mobile)).

Live at **https://pepa.kumarjayaranga.com**

![Agent Pepa: one agent, two bodies](og.png)

## What is here

| File | What it is |
|---|---|
| `index.html` | The whole site in one file. This is what gets served. |
| `robots.txt`, `sitemap.xml` | For search engines. Written by `build.py`. |
| `src/style.css`, `src/body.html`, `src/app.js` | The source: styles, content and the small script (Map, timers, STOP key). |
| `src/emblem.webp`, `src/favicon.png` | Agent Pepa's own emblem, inlined into the page at build time. |
| `build.py` | Puts the source together into `index.html`. Python 3, standard library only. |
| `og.png` | The picture shown when the link is shared. |
| `CNAME` | The custom domain for GitHub Pages. |

## Change it

Edit the files in `src/`, then:

```bash
python3 build.py
```

Open `index.html` in a browser to check it, then commit and push. GitHub Pages serves the `main` branch.

## How the animation works

There is no animation library and no video. Every scene is HTML and CSS; the Map in the hero is a small canvas.
Each scene has one clock, a CSS number `--t` that runs from 0 to 100 through its loop, and every part of the scene
works out its own state from it. Scenes that are off screen pause, the STOP key in the top bar freezes everything,
and with "reduce motion" switched on the page shows each scene as a finished still.

## Licence

Copyright © 2026 Kumar Jayaranga. Open source under the [MIT licence](LICENSE): use it, change it and share it,
as long as the copyright notice stays with it.

## Notes

- Fan-made, non-commercial project. The control room's look and a few of its names (Sector 5, X.A.N.A., life
  points, towers) are a tribute to the animated series *Code Lyoko*. Not affiliated with or endorsed by the owners
  of the series, and no artwork from the show is used.
- The screens on the page are drawings of the Control Room with example jobs, not recordings.
