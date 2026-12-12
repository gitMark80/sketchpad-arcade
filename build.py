#!/usr/bin/env python3
"""Builds the Sketchpad Arcade static site into ./site from games.json and ./src.

Sketchpad Arcade is the pencil-sketchbook twin of Beach Day Arcade (the repo root). Each game here is a
restyled copy of a Beach Day Arcade game under the same slug; sketchify.py makes its pencil art.

Add a game: put its standalone HTML file in src/games/<slug>.html, a square
thumbnail in src/img/<slug>.jpg, add an entry to games.json, then run
`python3 build.py`. Upload the ./site folder to Vercel or Netlify.
"""
import json, html, shutil, re, os
from pathlib import Path

ROOT = Path(__file__).parent
CFG = json.loads((ROOT / "games.json").read_text())
SITE = CFG["site"]
GAMES = CFG["games"]

# Every game needs an "added" date (YYYY-MM-DD) for the "New this week" row.
# A game without one gets today's date (Central time) written into games.json.
def stamp_added_dates():
    from datetime import datetime
    from zoneinfo import ZoneInfo
    today = datetime.now(ZoneInfo("America/Chicago")).strftime("%Y-%m-%d")
    changed = False
    for g in GAMES:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(g.get("added", ""))):
            items = [(k, v) for k, v in g.items() if k != "added"]
            at = next((i + 1 for i, (k, _) in enumerate(items) if k == "genre"), len(items))
            items.insert(at, ("added", today))
            g.clear(); g.update(items)
            changed = True
    if changed:
        (ROOT / "games.json").write_text(json.dumps(CFG, indent=2, ensure_ascii=False) + "\n")
stamp_added_dates()
OUT = ROOT / "site"

# Notebook paper behind every page and game: "grid" (graph-paper journal) or "lined" (ruled notebook with a margin).
# Set "paper" in games.json site settings. Laid over the existing cream paper grain.
NOISE = "url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/%3E%3CfeColorMatrix values='0 0 0 0 .3 0 0 0 0 .3 0 0 0 0 .3 0 0 0 .07 0'/%3E%3C/filter%3E%3Crect width='160' height='160' filter='url(%23n)'/%3E%3C/svg%3E\")"
PAPERS = {
    "grid": ("linear-gradient(rgba(47,111,181,.14) 1px,transparent 1px),linear-gradient(90deg,rgba(47,111,181,.14) 1px,transparent 1px),"
             "linear-gradient(rgba(47,111,181,.10) 1px,transparent 1px),linear-gradient(90deg,rgba(47,111,181,.10) 1px,transparent 1px)," + NOISE,
             "120px 120px,120px 120px,24px 24px,24px 24px,160px 160px", "-1px -1px"),
    "lined": ("linear-gradient(90deg,transparent 46px,rgba(196,74,74,.38) 46px,rgba(196,74,74,.38) 48px,transparent 48px),"
              "linear-gradient(transparent 29px,rgba(47,111,181,.22) 29px,rgba(47,111,181,.22) 30px)," + NOISE,
              "100% 100%,100% 30px,160px 160px", "0 0"),
}
def paper_css(kind=None):
    img, size, pos = PAPERS[kind or os.environ.get("PAPER") or SITE.get("paper", "grid")]
    return f"html body{{background-color:#f6f3ea!important;background-image:{img}!important;background-size:{size}!important;background-position:{pos}!important;background-attachment:local!important}}"
PAPER_STYLE = "<style>" + paper_css() + "</style>"
E = html.escape

ADSENSE_CLIENT = "ca-pub-6837573645630599"
ADSENSE = f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={ADSENSE_CLIENT}" crossorigin="anonymous"></script>\n'
ANALYTICS = '<script>window.va=window.va||function(){(window.vaq=window.vaq||[]).push(arguments)};</script>\n<script defer src="/_vercel/insights/script.js"></script>\n'
# src/arcade.js (shared with Beach Day Arcade): recently played, Up Next, pause, anonymous engagement tallies.
# Served as /arcade.js with a content hash so browsers cache it between pages.
import hashlib
ARC_SRC = (ROOT / "src" / "arcade.js").read_text()
ARC_VER = hashlib.sha1(ARC_SRC.encode()).hexdigest()[:8]
ARC_CSS = """<style>
.arc-next{display:flex;flex-direction:column;align-items:center;gap:6px;margin:8px auto 0;max-width:100%;pointer-events:auto;position:relative;z-index:5}
.arc-up{display:flex;align-items:center;gap:8px;max-width:100%;padding:5px 12px 5px 5px;text-decoration:none;color:#2e2e33;background:#f6f3ea;border:2px dashed #55555c;border-radius:15px 255px 15px 225px/225px 15px 255px 15px;font:400 1.05rem/1.1 "Patrick Hand","Comic Sans MS",cursive;text-align:left}
.arc-up img{width:40px;height:40px;flex:none;border:2px solid #2e2e33;border-radius:8px;object-fit:cover;background:#efeadd}
.arc-up span{min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.arc-up small{display:block;font-size:.8rem;color:#7a7a80;text-transform:uppercase;letter-spacing:.06em}
.arc-bk{font:400 .95rem/1.2 "Patrick Hand","Comic Sans MS",cursive;color:#55555c;text-decoration:underline wavy #c99a1a;text-underline-offset:3px;text-align:center}
.arc-pause{flex:none;display:inline-flex;align-items:center;justify-content:center;width:38px;height:38px;padding:0;cursor:pointer;color:#2e2e33;background:#f6f3ea;border:2px solid #2e2e33;border-radius:15px 255px 15px 225px/225px 15px 255px 15px;box-shadow:2px 2px 0 #55555c}
.arc-pause svg{width:16px;height:16px}.arc-pause:active{transform:translate(2px,2px);box-shadow:none}.arc-pause[hidden]{display:none!important}
.arc-veil{position:fixed;inset:0;z-index:10050;display:grid;place-items:center;padding:16px;background:rgba(246,243,234,.82)}
.arc-card{width:100%;max-width:320px;text-align:center;background:#f6f3ea;border:2px solid #2e2e33;border-radius:255px 15px 225px 15px/15px 225px 15px 255px;padding:18px 16px 14px;box-shadow:4px 4px 0 #55555c;font-family:"Patrick Hand","Comic Sans MS",cursive}
.arc-card h2{margin:0 0 6px;font:400 2rem/1.1 "Gloria Hallelujah","Comic Sans MS",cursive;text-transform:uppercase;transform:rotate(-1.5deg)}
.arc-rot{display:none;margin:0 0 6px;color:#55555c;font-size:1.1rem}html.arc-sideways .arc-rot{display:block}html.arc-sideways .arc-go{opacity:.45}
.arc-go{appearance:none;cursor:pointer;width:100%;margin-top:6px;padding:10px;font:400 1.6rem/1 "Gloria Hallelujah","Comic Sans MS",cursive;text-transform:uppercase;color:#2e2e33;background:#f3e6b0;border:2px solid #2e2e33;border-radius:15px 255px 15px 225px/225px 15px 255px 15px;box-shadow:4px 4px 0 #55555c}
.arc-more{display:inline-block;margin-top:12px;color:#2e2e33;font-size:1.1rem}
.arc-go:focus-visible,.arc-more:focus-visible,.arc-pause:focus-visible,.arc-up:focus-visible,.arc-bk:focus-visible{outline:3px solid #2e2e33;outline-offset:2px}
</style>"""

def arc_tag(cfg):
    """The page's ARC config plus the shared script (see src/arcade.js)."""
    return "<script>window.ARC=" + json.dumps(cfg, ensure_ascii=False).replace("</", "<\\/") + f';</script>\n<script defer src="/arcade.js?v={ARC_VER}"></script>\n'

def clean_links(h):
    """Internal links point straight at the clean URL Vercel serves (/2048-drop), not at 2048-drop.html, which Vercel
    answers with a 308 redirect first. ../ and index.html resolve to the site root."""
    def sub(m):
        path = m.group(2)
        path = "" if path in ("index", "../index", "") else path
        return f'href="/{path}{m.group(3) or ""}{m.group(4) or ""}"'
    h = re.sub(r'href="((?:\.\./)*)((?:[a-z0-9_-]+/)*[a-z0-9_-]+)\.html(\?[^"#]*)?(#[^"]*)?"', lambda m: sub(m) if not m.group(2).startswith("http") else m.group(0), h)
    return h.replace('href="../"', 'href="/"').replace("href='../'", "href='/'")

def related(g, n=8):
    """Games to suggest from this one: its own related list, then the same genre (picks first), then the site's picks."""
    order = list(g.get("related", [])) + [x for x in SITE.get("picks", []) if BY_SLUG.get(x, {}).get("genre") == g["genre"]] + \
        [x["slug"] for x in GAMES if x["genre"] == g["genre"]] + list(SITE.get("picks", [])) + [x["slug"] for x in GAMES]
    out = []
    for x in order:
        if x != g["slug"] and x in BY_SLUG and x not in out and not BY_SLUG[x].get("play_url"): out.append(x)
    return [BY_SLUG[x] for x in out[:n]]

FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Gloria+Hallelujah&family=Patrick+Hand&display=swap">'

CSS = """
/* Sketchpad Arcade: every page is a sketchbook page. Paper with a faint grain, graphite ink, wobbly hand-drawn borders,
   handwriting fonts, and coloured-pencil accents only where a kid would have reached for one. */
:root{--paper:#f6f3ea;--paper-2:#efeadd;--ink:#2e2e33;--pencil:#55555c;--muted:#7a7a80;--faint:#c9c6bc;
--yellow:#c99a1a;--yellow-wash:#f3e6b0;--orange:#d9661a;--blue:#2f6fb5;--blue-wash:#d6e4f2;--green:#5a9a6a;--green-wash:#dcebdd;--pink:#c45a8a;--pink-wash:#f0d5e2;
--display:"Gloria Hallelujah","Comic Sans MS","Chalkboard SE",cursive;--body:"Patrick Hand","Comic Sans MS","Chalkboard SE",cursive;
--wob:255px 15px 225px 15px/15px 225px 15px 255px;--wob2:15px 255px 15px 225px/225px 15px 255px 15px;color-scheme:light}
*,*::before,*::after{box-sizing:border-box}
body{margin:0;background-color:var(--paper);color:var(--ink);font-family:var(--body);font-size:19px;line-height:1.45;
background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/%3E%3CfeColorMatrix values='0 0 0 0 .3 0 0 0 0 .3 0 0 0 0 .3 0 0 0 .07 0'/%3E%3C/filter%3E%3Crect width='160' height='160' filter='url(%23n)'/%3E%3C/svg%3E")}
a{color:inherit}
img{max-width:100%;display:block}
.wrap{max-width:1100px;margin:0 auto;padding-inline:16px}
.top{border-bottom:2px solid var(--ink)}
.nav{display:flex;align-items:center;justify-content:space-between;gap:16px;padding-block:12px}
.logo{display:flex;align-items:center;gap:10px;text-decoration:none;font-family:var(--display);font-size:1.5rem;line-height:1;letter-spacing:.04em;text-transform:uppercase;color:var(--ink);transform:rotate(-1.5deg);white-space:nowrap}
.logo svg{width:34px;height:34px;flex:none}
.homehead{display:grid;gap:4px;padding-block:22px 6px;text-align:center}
.homehead h1{font-size:clamp(2.2rem,7vw,4rem);line-height:1.05;text-transform:uppercase;letter-spacing:.04em;transform:rotate(-1.5deg)}
.homehead p{margin:6px auto 0;max-width:46ch;color:var(--pencil);font-size:1.15rem}
.sr-only{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap;border:0}
.nav ul{display:flex;gap:6px;list-style:none;margin:0;padding:0}
.nav a.link{text-decoration:none;padding:8px 12px}
a:focus-visible,button:focus-visible{outline:3px solid var(--ink);outline-offset:3px;border-radius:8px}
h1,h2,h3{font-family:var(--display);font-weight:400;line-height:1.15;text-wrap:balance;margin:0}
.genrelinks{margin:.2rem 0 .9rem;color:var(--muted);font-size:.95rem}.genrelinks a{color:var(--ink);text-decoration:underline;text-underline-offset:3px;margin:0 .35rem}
.chips{display:flex;gap:10px;justify-content:center;padding-block:14px 22px;flex-wrap:wrap}
.chip{appearance:none;cursor:pointer;font-family:var(--body);font-size:1.1rem;line-height:1;padding:9px 18px;border:2px dashed var(--pencil);border-radius:var(--wob);white-space:nowrap;background:var(--paper);color:var(--ink);transition:transform .12s}
.chip:hover{transform:translateY(-1px)}
.chip[aria-pressed="true"]{border-style:solid;border-color:var(--ink);background:var(--yellow-wash);box-shadow:2px 2px 0 var(--pencil)}
@media (max-width:520px){.chips{gap:7px}.chip{flex:1;min-width:0;font-size:1rem;padding:8px 6px}}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:20px}
.card{display:flex;flex-direction:column;background:var(--paper);border:2px solid var(--ink);border-radius:var(--wob);overflow:hidden;text-decoration:none;box-shadow:3px 3px 0 var(--pencil);transition:transform .15s,box-shadow .15s}
.card:nth-child(2n){border-radius:var(--wob2)}
.card:hover{transform:translate(-2px,-2px) rotate(-.6deg);box-shadow:5px 5px 0 var(--pencil)}
.card .thumb{aspect-ratio:1;width:100%;height:auto;object-fit:cover;background:var(--paper-2);border-bottom:2px solid var(--ink)}
.card .body{padding:10px 12px 12px;display:flex;flex-direction:column;align-items:flex-start;gap:6px;min-width:0}
.card h3{font-size:1.35rem}
.card p{margin:0;color:var(--muted);font-size:.95rem;line-height:1.4}
.tag{align-self:center;font-size:.9rem;text-transform:uppercase;letter-spacing:.08em;padding:2px 10px;border:2px solid var(--pink);border-radius:var(--wob);background:var(--pink-wash);color:var(--ink)}
.tag.arcade{border-color:var(--blue);background:var(--blue-wash)}
.tag.word{border-color:var(--yellow);background:var(--yellow-wash)}
.tag.puzzle{border-color:var(--green);background:var(--green-wash)}
.tag.versus{border-color:var(--pink);background:var(--pink-wash)}
.also{margin-top:28px;display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px;background:var(--paper);border:2px dashed var(--pencil);border-radius:var(--wob2);padding:18px 20px}
.also p{margin:0}

/* Editorial game guidance shares the notebook's imperfect paper, pencil borders and muted colored strokes. */
.card .body{padding:10px 12px 12px;display:flex;flex-direction:column;gap:6px;align-items:flex-start;min-width:0}
.card .body .tag{align-self:flex-start}
.card .body h3{margin:0;font-size:1.15rem;line-height:1.25;color:var(--ink)}
.card .body p{margin:0;font-size:.92rem;line-height:1.35;color:var(--pencil)}
.strip .card .body h3{font-size:1.05rem}
.strip .card .body p{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.editor-guide{margin:24px 0 30px;padding:22px 24px;background:var(--paper-2);border:2px dashed var(--pencil);border-radius:var(--wob2)}
.editor-guide h2{font-family:var(--display);font-size:1.8rem;margin:0 0 10px}
.editor-guide>p{margin:0 0 16px;line-height:1.45;color:var(--pencil);max-width:82ch}
.guide-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:16px}
.guide-card{padding:14px 15px;background:var(--paper);border:2px solid var(--pencil);border-radius:var(--wob);box-shadow:2px 2px 0 var(--faint)}
.guide-card:nth-child(2n){border-radius:var(--wob2)}
.guide-card h3{font-size:1.15rem;margin:0 0 8px}
.guide-card p{margin:0;font-size:1rem;color:var(--ink);line-height:1.5}
.guide-card a,.editor-guide a{color:#225a94;text-decoration:underline;text-underline-offset:3px;font-weight:600}
.editor-guide .guide-more{margin:16px 0 0;color:var(--ink)}
@media(max-width:720px){.card .body{padding:9px 10px 12px}.guide-card{padding:12px}.editor-guide{padding:17px 15px}}

.also.twin{margin:0 0 28px}
.allgames{display:flex;justify-content:center;margin:22px 0 0}
.book{display:grid;grid-template-columns:150px minmax(0,1fr);gap:22px;align-items:center;margin:8px 0 26px;background:var(--paper);border:2px solid var(--ink);border-radius:var(--wob);padding:18px 22px;box-shadow:4px 4px 0 var(--pencil)}
.book .bookcov img.pg{background:#fff;transform:rotate(1.5deg)}
.book .bookcov img{display:block;width:100%;height:auto;border:2px solid var(--ink);border-radius:4px;box-shadow:3px 3px 0 var(--pencil);transform:rotate(-2deg)}
.book h2{font-size:1.6rem;margin:4px 0 6px;text-transform:uppercase;letter-spacing:.03em}
.book p{margin:0 0 12px;max-width:56ch;line-height:1.45}
.book .kicker{font-family:var(--display);color:var(--pencil);font-size:1rem;letter-spacing:.04em;text-transform:uppercase}
.bookbtns{display:flex;flex-wrap:wrap;align-items:center;gap:10px 18px}
.aff{font-size:.85rem;color:var(--muted);margin:10px 0 0!important}
.bookpage .hero .cover img{aspect-ratio:auto}
.bookbuy{display:flex;flex-direction:column;align-items:center;gap:16px;text-align:center}
.bookbuy .cover{align-self:stretch}
.bookbuy .aff{margin:0!important}
.bookbuy .btn{white-space:nowrap;width:auto}
@media (max-width:620px){.bookbuy .btn{font-size:1.05rem;padding:10px 20px}}
.shelf{margin-top:8px}
.shelfhead{font-size:clamp(1.9rem,5vw,2.6rem);text-transform:uppercase;letter-spacing:.05em;margin:18px 0 14px;padding-bottom:6px;border-bottom:3px solid var(--ink)}
.shelf .books{margin-bottom:10px}
.tag.bk{border-color:var(--orange,#e0893a);background:var(--yellow-wash)}.samples{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px;margin:8px 0 28px}
.samples a{display:block}
.samples img{width:100%;height:auto;background:#fff;border:2px solid var(--ink);border-radius:var(--wob2);box-shadow:3px 3px 0 var(--pencil)}
@media (max-width:620px){.book{grid-template-columns:96px minmax(0,1fr);gap:14px;padding:14px}.book h2{font-size:1.25rem}.book p{font-size:.98rem}.samples{gap:8px}}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;font-family:var(--display);font-size:1.25rem;letter-spacing:.04em;text-transform:uppercase;text-decoration:none;color:var(--ink);background:var(--yellow-wash);border:2px solid var(--ink);border-radius:var(--wob2);padding:10px 28px;box-shadow:4px 4px 0 var(--pencil);transition:transform .1s}
.btn:active{transform:translate(3px,3px);box-shadow:1px 1px 0 var(--pencil)}
.btn.small{font-size:1rem;padding:7px 16px;box-shadow:3px 3px 0 var(--pencil)}
.crumbs{font-size:1rem;color:var(--muted);padding-block:18px 8px}
.crumbs a{text-decoration:none}.crumbs a:hover{text-decoration:underline}
.hero{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.1fr);gap:32px;align-items:center;padding-block:8px 28px}
.cover{position:relative;border:2px solid var(--ink);border-radius:var(--wob);overflow:hidden;box-shadow:5px 5px 0 var(--pencil);background:var(--paper-2)}
.cover img{aspect-ratio:1;width:100%;height:auto;object-fit:cover}
.cover .btn{position:absolute;left:50%;bottom:22px;transform:translateX(-50%)}
.cover .btn:active{transform:translate(calc(-50% + 3px),3px)}
.info{display:flex;flex-direction:column;gap:14px;min-width:0}
.info h1{font-size:clamp(2.2rem,5vw,3.2rem);text-transform:uppercase;letter-spacing:.03em}
.lead{margin:0;font-size:1.15rem;color:var(--pencil);max-width:60ch}
.facts{display:flex;flex-wrap:wrap;gap:8px;margin:0;padding:0;list-style:none}
.facts li{background:var(--paper);border:2px solid var(--pencil);border-radius:var(--wob);padding:4px 12px;font-size:.95rem;color:var(--ink)}
.cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:20px;padding-block:8px 28px}
.panel{background:var(--paper);border:2px solid var(--ink);border-radius:var(--wob2);padding:18px 22px;box-shadow:3px 3px 0 var(--pencil)}
.panel:nth-child(2n){border-radius:var(--wob)}
.panel.about{margin:0 0 28px}
.guide-jump{text-underline-offset:.2em;color:var(--ink)}
.illustrated-guide{display:grid;gap:1rem;align-items:start}
@media(min-width:650px){.illustrated-guide{grid-template-columns:minmax(14rem,18rem) minmax(0,1fr);gap:1.5rem}}
.panel.about figure{margin:0;max-width:18rem}
.panel.about figure img{width:auto;max-width:100%;height:auto;max-height:32rem}
.panel.about figcaption{margin-top:.4rem;font-size:1rem;color:var(--pencil)}
.panel.about p{margin:0 0 10px;line-height:1.5;max-width:70ch}
.panel h2{font-size:1.5rem;margin-bottom:10px;text-transform:uppercase;letter-spacing:.03em}
.panel ol,.panel ul{margin:0;padding-left:1.3em;display:flex;flex-direction:column;gap:8px}
.panel li{max-width:65ch}
.prose{max-width:68ch;padding-block:24px 40px}
.prose h1{font-size:2.4rem;margin-bottom:14px;text-transform:uppercase}
.prose h2{font-size:1.5rem;margin:28px 0 8px}
.prose p,.prose li{color:var(--ink)}
.prose p{line-height:1.6}
.prose .date{font-size:.95rem;color:var(--muted);margin-top:-6px}
.homeabout{max-width:72ch;margin:8px auto 0;padding-block:28px 10px;border-top:2px dashed var(--line,#c9c4b4)}
.homeabout h2{font-size:1.5rem;margin:24px 0 8px}
.homeabout h2:first-child{margin-top:0}
.newslist,.newsindex{list-style:none;margin:0;padding:0}
.newslist li{margin:0 0 8px}
.newslist .date{font-size:.9rem;color:var(--muted);margin-left:6px}
.newsindex li{margin:0 0 26px}
.newsindex h2{margin:0 0 4px}
.newsindex h2 a{text-decoration:none}.newsindex h2 a:hover{text-decoration:underline}
.newsindex p{margin:0 0 4px}
.backlink{margin-top:32px}
section>h2.sec{font-size:1.8rem;margin:10px 0 16px;text-transform:uppercase;letter-spacing:.03em}
footer{margin-top:40px;border-top:2px solid var(--ink);color:var(--pencil)}
footer a{color:var(--ink)}
footer .wrap{display:flex;flex-wrap:wrap;justify-content:space-between;gap:12px;padding-block:22px;font-size:1rem}
footer ul{display:flex;flex-wrap:wrap;gap:10px 16px;list-style:none;margin:0;padding:0}
@media (max-width:720px){.hero{grid-template-columns:1fr;gap:20px}.grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}.card h3{font-size:1.1rem}.card p{font-size:.85rem}.card .body{padding:6px 10px 8px}.nav{flex-wrap:wrap}}
@media (max-width:360px){.grid{grid-template-columns:1fr}}
@media (prefers-reduced-motion:reduce){.card{transition:none}.card:hover{transform:none}}
.navr{display:flex;align-items:center;gap:8px}
.sharebtn{appearance:none;cursor:pointer;display:inline-flex;align-items:center;gap:7px;font-family:var(--body);font-size:1.1rem;line-height:1;padding:8px 14px 8px 12px;border:2px solid var(--ink);border-radius:var(--wob);background:var(--paper);color:var(--ink);box-shadow:2px 2px 0 var(--pencil);transition:transform .12s}
.sharebtn:active{transform:translate(2px,2px);box-shadow:none}
.homebtn{text-decoration:none;background:var(--yellow-wash);border-radius:var(--wob2)}
.sharebtn svg{flex:none;width:18px;height:18px}
@media (max-width:720px){.nav{flex-wrap:nowrap!important}}
@media (max-width:460px){.nav{gap:6px}.navr{gap:4px}.logo{font-size:1.15rem}.logo svg{width:26px;height:26px}.sharebtn{font-size:1rem;padding:7px 10px 7px 9px;gap:5px}}
@media (max-width:379px){.sharebtn span{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}.sharebtn{padding:8px}}
.btn.share{background:var(--paper);cursor:pointer}
.btnrow{display:flex;flex-wrap:wrap;gap:12px;align-items:center}
/* Home rows: sideways-scrolling strips above the full grid */
.row{margin-bottom:22px}
.row>h2.sec{margin:6px 0 12px;font-size:1.6rem}
.strip{display:grid;grid-auto-flow:column;grid-auto-columns:200px;gap:16px;overflow-x:auto;overscroll-behavior-x:contain;scroll-snap-type:x mandatory;scroll-padding-inline:16px;
  margin-inline:-16px;padding:4px 16px 18px;scrollbar-width:thin;scrollbar-color:var(--faint) transparent}
.strip .card{scroll-snap-align:start}
@media (max-width:720px){.strip{grid-auto-columns:40%;gap:12px}.row>h2.sec{font-size:1.35rem}}
@media (max-width:360px){.strip{grid-auto-columns:62%}}
.sisterbtn{text-decoration:none;background:linear-gradient(180deg,#bfeaff 0%,#5ab9ea 55%,#2f8fd0 100%);color:#06324f;border:2px solid #2e2e33;border-radius:999px;font-family:system-ui,-apple-system,"Segoe UI",sans-serif;font-weight:800;font-size:.95rem}@media (max-width:680px){.navr .sharebtn:not(.homebtn):not(.sisterbtn) span{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}.navr .sharebtn:not(.homebtn):not(.sisterbtn){padding:8px}}
@media (max-width:680px){.logo{gap:6px;font-size:1rem!important;letter-spacing:.02em}.logo svg{width:22px!important;height:22px!important}.navr .sisterbtn{font-size:.85rem;padding:6px 9px;white-space:nowrap}.navr .homebtn{padding:7px 9px}}@media (max-width:680px){.logo span{white-space:normal;line-height:1;max-width:5.5em}}
@media (max-width:420px){.nav{gap:4px}.navr{gap:3px}.navr .sisterbtn{padding:5px 7px;gap:4px}.navr .homebtn{padding:6px 8px;gap:4px}.logo svg{width:18px!important;height:18px!important}}
"""

def sister_btn(cls="sharebtn sisterbtn"):
    x = SITE.get("sister")
    if not x: return ""
    return f'<a class="{cls}" href="{E(x["url"])}" title="Play the same games at {E(x["name"])}" aria-label="Visit {E(x["name"])}">{SISTER_ICON}<span>{E(x["short"])}</span></a>'

def footlink(rel, p, name, current):
    cur = ' aria-current="page"' if current else ""
    return f'<li><a href="{rel}{p}.html"{cur}>{name}</a></li>'

def page(title, desc, body, active="", full=True, canonical=None, extra_head="", share=None, rel="", arc=None, show_ads=False):
    """rel is the path back to the site root from this page ("" at the root, "../" inside news/)."""
    share = share or site_share()
    t = E(title)
    base = SITE.get("url", "").rstrip("/")
    canon = f'<link rel="canonical" href="{base}/{canonical}">\n<meta property="og:url" content="{base}/{canonical}">\n' if (base and canonical is not None) else ""
    icons = f'<link rel="icon" type="image/png" sizes="32x32" href="{base}/brand/icon-32.png?v=2">\n<link rel="icon" type="image/png" sizes="192x192" href="{base}/brand/icon-192.png?v=2">\n<link rel="apple-touch-icon" href="{base}/brand/apple-touch-icon.png?v=2">\n<meta name="theme-color" content="#f6f3ea">\n'
    if "og:image" not in extra_head:
        extra_head = f'<meta property="og:image" content="{base}/brand/share-2.jpg">\n' + extra_head
    img = re.search(r'og:image" content="([^"]+)"', extra_head).group(1)
    extra_head = (f'<meta property="og:type" content="website">\n<meta property="og:site_name" content="{E(SITE["name"])}">\n'
                  f'<meta name="twitter:card" content="summary_large_image">\n<meta name="twitter:title" content="{E(title)}">\n'
                  f'<meta name="twitter:description" content="{E(desc)}">\n<meta name="twitter:image" content="{img}">\n' + extra_head)
    extra_head += arc_tag(arc or {"page": "other"}) + ARC_CSS + "\n"
    ad_loader = ADSENSE if show_ads else ""
    head = f'<title>{t}</title>\n{canon}{icons}{ad_loader}{ANALYTICS}{SHARE_CSS}\n<meta name="description" content="{E(desc)}">\n<meta property="og:title" content="{t}">\n<meta property="og:description" content="{E(desc)}">\n{FONTS}\n{extra_head}<style>{CSS}</style>\n{PAPER_STYLE}\n'
    nav = f'''<div class="top"><nav class="wrap nav" aria-label="Main">
<a class="logo" href="{rel}index.html">{LOGO_SVG}<span>{E(SITE["name"])}</span></a>
<div class="navr"><a class="sharebtn homebtn" href="{rel}index.html"{' aria-current="page"' if active=="games" else ""}>{HOME_ICON}<span>Home</span></a>
<button class="sharebtn" type="button" {share}>{SHARE_ICON}<span>Share</span></button>{sister_btn()}</div>
</nav></div>'''
    links = [(x["slug"], f"{k} games") for k, x in GENRE_PAGES.items() if any(g["genre"] == k for g in GAMES)] + [(b["slug"], b["short"]) for b in BOOKS] + [("about", "About"), ("news", "News"), ("contact", "Contact"), ("privacy", "Privacy"), ("terms", "Terms")]
    foot = f'''<footer><div class="wrap"><span>© 2026 {E(SITE["owner"])}. {E(SITE.get("location", ""))}<br>Free games, no downloads.{"<br>As an Amazon Associate I earn from qualifying purchases." if BOOKS else ""}</span>
<ul>{"".join(footlink(rel, p, n, active == p) for p, n in links)}</ul></div></footer>'''
    content = f"{nav}\n<main>{body}</main>\n{foot}\n{SHARE_JS}"
    if not full:  # fragment for the claude.ai preview, which supplies its own document shell
        return clean_links(head + content)
    return clean_links(f'<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width,initial-scale=1">\n{head}</head>\n<body>\n{content}\n</body>\n</html>\n')

BOOKS = SITE.get("books") or ([SITE["book"] | {"slug": "coloring-book", "dir": "book", "short": "Coloring Book"}] if SITE.get("book") else [])
BOOK = BOOKS[0] if BOOKS else None  # the first book is the one promoted when a game has no page of its own

def book_link(label, b=None, cls="btn small"):
    b = b or BOOK
    return f'<a class="{cls}" href="{E(b["url"])}" rel="sponsored noopener" target="_blank">{label}</a>'

def book_with_page(g):
    """The book that has this game's own coloring page (src/<dir>/pages/<slug>.webp), or None."""
    for b in BOOKS:
        if (ROOT / "src" / b["dir"] / "pages" / f'{g["slug"]}.webp').exists(): return b
    return None

BOOK_CTA = "Love the games? Bring your favorite characters to life with the Sketchpad Arcade Coloring Books!"

def book_card(rel="", kicker="New: the coloring book", heading=None, g=None):
    """A promo for a Sketchpad Arcade coloring book (paperback on Amazon, affiliate link).
    On a game's page it shows that game's own coloring page from whichever book has one."""
    if not BOOKS: return ""
    b = (g and book_with_page(g)) or BOOK
    own = bool(g) and b is book_with_page(g)
    img = (f'<img class="pg" src="{rel}{b["dir"]}/pages/{g["slug"]}.webp" alt="{E(g["name"])} coloring page from the {E(b["title"])}" width="598" height="800" loading="lazy">' if own
           else f'<img src="{rel}{b["dir"]}/cover.jpg" alt="{E(b["title"])} cover" width="620" height="802" loading="lazy">')
    pitch = (f'{E(g["name"])} has its own page in the {E(b["title"])}, along with lots of other games from the site, on big 8.5 × 11-inch pages.' if own
             else E(b["pitch"]))
    if g: pitch = f'{E(BOOK_CTA)} {pitch}'
    return f'''<aside class="book" aria-label="{E(b["title"])}">
<a class="bookcov" href="{rel}{b["slug"]}.html">{img}</a>
<div><span class="kicker">{E(kicker)}</span><h2>{E(heading or b["title"])}</h2><p>{pitch}</p>
<div class="bookbtns">{book_link("Get it on Amazon", b)}<a href="{rel}{b["slug"]}.html">See inside</a></div>
<p class="aff">As an Amazon Associate I earn from qualifying purchases.</p></div>
</aside>'''

def book_shelf():
    """Home page Books section: each coloring book as a card the same size as the game cards, linking to its page."""
    if not BOOKS: return ""
    cards = "".join(f'''<a class="card" href="{b["slug"]}.html" aria-label="{E(b["title"])}" title="{E(b["title"])}">
<img class="thumb" src="img/t/book-{b["slug"]}.webp" alt="{E(b["title"])}" width="400" height="400" loading="lazy" decoding="async">
<div class="body"><span class="tag bk">Book</span></div></a>''' for b in BOOKS)
    return f'''<section class="shelf" aria-labelledby="books-head"><h2 class="shelfhead" id="books-head">Books</h2>
<div class="strip books">{cards}</div></section>'''

def in_book(b):
    """Games with a page in this book: the samples first, then the rest A to Z."""
    pages = sorted(p.stem for p in (ROOT / "src" / b["dir"] / "pages").glob("*.webp")) if (ROOT / "src" / b["dir"] / "pages").exists() else []
    order = [x for x in b.get("samples", []) if x in BY_SLUG] + [x for x in pages if x in BY_SLUG and x not in b.get("samples", [])]
    return [BY_SLUG[x] for x in order] or sorted(GAMES, key=lambda g: g["name"].lower())

def book_page(b):
    li = "".join(f"<li>{E(x)}</li>" for x in b["facts"])
    others = [o for o in BOOKS if o is not b]
    ld = {"@context": "https://schema.org", "@type": "Book", "name": b["title"], "bookFormat": "https://schema.org/Paperback",
          "isbn": b.get("isbn"), "publisher": {"@type": "Organization", "name": SITE["owner"]},
          "audience": {"@type": "PeopleAudience", "suggestedMinAge": 6, "suggestedMaxAge": 12}, "url": f'{SITE["url"].rstrip("/")}/{b["slug"]}'}
    ld["image"] = f'{SITE["url"].rstrip("/")}/{b["dir"]}/cover.jpg'
    ld["offers"] = {"@type": "Offer", "url": b["url"].split("?")[0], "availability": "https://schema.org/InStock"}
    ld = {k: v for k, v in ld.items() if v is not None}
    samples = [x for x in b.get("samples", []) if x in BY_SLUG]
    more = "".join(f'''<aside class="book" aria-label="{E(o["title"])}"><a class="bookcov" href="{o["slug"]}.html"><img src="{o["dir"]}/cover.jpg" alt="{E(o["title"])} cover" width="620" height="802" loading="lazy"></a>
<div><span class="kicker">Also in the series</span><h2>{E(o["title"])}</h2><p>{E(o["pitch"])}</p>
<div class="bookbtns">{book_link("Get it on Amazon", o)}<a href="{o["slug"]}.html">See inside</a></div></div></aside>''' for o in others)
    body = f'''<div class="wrap bookpage">
<div class="hero">
  <div class="bookbuy"><div class="cover"><img src="{b["dir"]}/cover.jpg" alt="{E(b["title"])} cover" width="620" height="802"></div>
    {book_link("Order the coloring book", b, "btn")}
    <p class="aff">As an Amazon Associate I earn from qualifying purchases.</p></div>
  <div class="info">
    <span class="tag">Paperback</span>
    <h1>{E(b["title"])}</h1>
    <p class="lead"><b>{E(BOOK_CTA)}</b> {E(b["pitch"])}</p>
    <ul class="facts">{li}</ul>
  </div>
</div>
<h2 class="sec">A peek inside</h2>
<div class="samples">{"".join(f'<a href="{x}.html"><img src="{b["dir"]}/pages/{x}.webp" alt="{E(BY_SLUG[x]["name"])} coloring page" width="598" height="800" loading="lazy"></a>' for x in samples)}</div>
<section class="panel about"><h2>Color it, then play it</h2>
<p>Every design in the book comes from a game on Sketchpad Arcade. Color your favorites, then come back here and play their games for free.</p>
<p>Grab colored pencils or crayons. If you use markers, slip a spare sheet behind the page to protect the next design.</p>
<p>{book_link("Order the coloring book", b, "btn small")}</p></section>
{more}
<section><h2 class="sec">Play the games in this book</h2><div class="grid">{"".join(card(g, " data-arc-rel") for g in in_book(b)[:12])}</div>
<p class="allgames"><a class="btn small" href="index.html#games-head">See all {len(GAMES)} games</a></p></section>
</div>
<script type="application/ld+json">{json.dumps(ld)}</script>'''
    return page(f'{b["title"]} | {SITE["name"]}', f'{b["title"]}: {b["pitch"]} Paperback on Amazon.', body, b["slug"], canonical=b["slug"],
                extra_head=f'<meta property="og:image" content="{SITE["url"].rstrip("/")}/{b["dir"]}/share.jpg">\n', arc={"page": "book", "slug": b["slug"]})

def card(g, attrs=""):
    cls = "tag " + g["genre"].lower()
    return f'''<a class="card" href="{g["slug"]}.html"{attrs} data-slug="{E(g["slug"])}" data-added="{E(g["added"])}" data-genre="{E(g["genre"])}" aria-label="{E(g["name"])}, {E(g["genre"])} game" title="{E(g["name"])}">
<img class="thumb" src="img/t/{g["slug"]}.webp" alt="{E(g["name"])}" loading="lazy" decoding="async" width="400" height="400">
<div class="body"><span class="{cls}">{E(g["genre"])}</span><h3>{E(g["name"])}</h3><p>{E(g["tagline"])}</p></div></a>'''

# Static genre pages (/puzzle-games, /word-games, ...): one indexable page per genre with real text, for searches
# like "free word games" that the JavaScript-filtered home page can't rank for.
GENRE_PAGES = {
    "Puzzle": {"slug": "puzzle-games", "title": "Free Online Puzzle Games, Hand-Drawn in Pencil",
               "meta": "Free online puzzle games drawn in pencil: sudoku, minesweeper, match-3, block puzzles, logic grids and sorting games. Play in your browser, no downloads.",
               "intro": ["Puzzle games are the ones about thinking a few moves ahead. Every game here is drawn by hand on a sketchbook page and plays in your browser on a phone, tablet or computer, with nothing to install and no account to make.",
                         "You'll find classics redrawn in pencil, like sudoku, minesweeper, Mastermind and Tri Peaks solitaire, next to block puzzles, match-3 games, ink-sorting and tile-matching games. Most save your progress on your own device, so you can pick up where you left off."]},
    "Word": {"slug": "word-games", "title": "Free Online Word Games for Kids and Grown-Ups",
             "meta": "Free online word games drawn in pencil: word searches, crosswords, hangman, Wordle-style guessing, connections puzzles and letter games. No downloads, no sign-ups.",
             "intro": ["Word games are about spelling, guessing and sorting. Each one is drawn by hand on a notebook page and plays in your browser, with clean word lists that are fine for the whole family.",
                       "There are word searches with new themes every round, crossword and letter-link games, hangman and secret-word guessing, a daily connections puzzle, and a word tile board game you can play with a friend by text."]},
    "Arcade": {"slug": "arcade-games", "title": "Free Online Arcade Games, Hand-Drawn in Pencil",
               "meta": "Free online arcade games drawn in pencil: endless runners, bubble shooters, mini golf, bowling, fruit slicing and more. Quick to learn, play in your browser.",
               "intro": ["Arcade games are the quick ones about timing and reflexes: a round takes a minute or two, and the fun is in beating your own best. Every game is hand-drawn and plays in your browser on a phone or computer.",
                         "Run, swing, slice, bowl and putt your way across a school desk and a sketchbook, with endless runners, a bubble shooter, mini golf, desk bowling, a snake game, a space shooter and a swinging superhero."]},
    "Versus": {"slug": "versus-games", "title": "Free Two-Player Games to Play with a Friend Online",
               "meta": "Free two-player games drawn in pencil: checkers, four in a row, tic-tac-toe, dots and boxes, pool, flick soccer and more. Play a friend by text, on one phone or against the bot.",
               "intro": ["Versus games are the ones you play against someone. Invite a friend by text and take turns whenever you like, pass one phone back and forth, or play the computer on Easy, Medium or Hard.",
                         "The set covers the games you'd scribble on paper in class, like tic-tac-toe, dots and boxes, SOS and a battleship-style boat hunt, plus checkers, four in a row, 8-ball pool, flick soccer and a draw-and-guess game for your group chat."]},
}

GENRE_GUIDES = {
  "Puzzle": "<section class=\"editor-guide\" aria-labelledby=\"choose-puzzle\"><h2 id=\"choose-puzzle\">Which puzzle should you try first?</h2><p>Start with the kind of thinking you enjoy. These aren't just pictures of puzzles: every game has a playable board and its own rules.</p><div class=\"guide-grid\"><article class=\"guide-card\"><h3>Number and deduction puzzles</h3><p><a href=\"/doodle-doku\">Doodle Doku</a> has classic 9×9 Sudoku with pencil notes. In <a href=\"/blot-sweeper\">Blot Sweeper</a>, use the numbers to identify hidden ink blots before opening safe squares.</p></article><article class=\"guide-card\"><h3>Sort, pour and plan</h3><p><a href=\"/ink-jars\">Ink Jars</a> rewards keeping an empty jar available while sorting colors. <a href=\"/paper-gates\">Paper Gates</a> asks you to clear a path for blocks to reach their matching exits.</p></article><article class=\"guide-card\"><h3>Short, satisfying rounds</h3><p>Try <a href=\"/scribble-blocks\">Scribble Blocks</a> to fit shapes into lines, or <a href=\"/margin-merge\">Margin Merge</a> to combine matching doodles without overflowing the jar.</p></article></div><p class=\"guide-more\">For more ways to think through a tricky board, read <a href=\"/news/pencil-puzzle-strategies\">five pencil-and-paper puzzle strategies</a>.</p></section>",
  "Word": "<section class=\"editor-guide\" aria-labelledby=\"choose-word\"><h2 id=\"choose-word\">Find a word game that fits your mood</h2><p>Choose between untimed searching, logic clues, letter chains and a competitive word board.</p><div class=\"guide-grid\"><article class=\"guide-card\"><h3>Relax with letters</h3><p><a href=\"/sketch-search\">Sketch Search</a> hides words in a graph-paper grid. <a href=\"/word-workshop\">Word Workshop</a> uses a letter wheel to fill in a crossword, with bonus points for extra words.</p></article><article class=\"guide-card\"><h3>Follow clues and connections</h3><p><a href=\"/save-the-doodle\">Save the Doodle</a> asks for letters before an eraser finishes its work. In <a href=\"/four-in-a-frame\">Four in a Frame</a>, sort sixteen words into four secret groups.</p></article><article class=\"guide-card\"><h3>Play a longer challenge</h3><p><a href=\"/letter-links\">Letter Links</a> turns twelve letters into linked words. <a href=\"/sketch-with-friends\">Sketch with Friends</a> lets two players build crossing words using paper letter tiles.</p></article></div><p class=\"guide-more\">Not sure which to play? Read <a href=\"/news/which-sketchpad-game\">our game-picking guide</a>.</p></section>",
  "Arcade": "<section class=\"editor-guide\" aria-labelledby=\"choose-arcade\"><h2 id=\"choose-arcade\">Pick a quick sketchbook challenge</h2><p>Arcade games are about timing, movement and improving your own best run. Find the style that suits you.</p><div class=\"guide-grid\"><article class=\"guide-card\"><h3>Steady hands and good timing</h3><p><a href=\"/doodle-darts\">Doodle Darts</a> rewards a well-timed throw. <a href=\"/pencil-putt\">Pencil Putt</a> lets you line up bank shots around desk objects across its mini-golf holes.</p></article><article class=\"guide-card\"><h3>Move, dodge and collect</h3><p><a href=\"/sketch-sprint\">Sketch Sprint</a> asks you to turn, jump and slide along a changing path. <a href=\"/pencil-patrol\">Pencil Patrol</a> is a maze chase between a stubby pencil and four erasers.</p></article><article class=\"guide-card\"><h3>Try unusual controls</h3><p><a href=\"/paper-plane-dash\">Paper Plane Dash</a> flies around the inside of a paper tube. <a href=\"/shoe-string-swing\">Shoe String Swing</a> uses a lasso to carry a caped character through different scenes.</p></article></div><p class=\"guide-more\">See <a href=\"/news/which-sketchpad-game\">which sketchbook game suits your next break</a>.</p></section>",
  "Versus": "<section class=\"editor-guide\" aria-labelledby=\"choose-versus\"><h2 id=\"choose-versus\">Play against a friend—or the computer</h2><p>These games use familiar notebook challenges and add interactive turns. Read each game page for its supported play modes before starting.</p><div class=\"guide-grid\"><article class=\"guide-card\"><h3>Draw a line and claim it</h3><p><a href=\"/box-doodles\">Box Doodles</a> asks you to claim squares by drawing their fourth sides. <a href=\"/doodle-sos\">Doodle SOS</a> rewards completing S-O-S across the paper grid.</p></article><article class=\"guide-card\"><h3>Play a classic match</h3><p><a href=\"/sketchers\">Sketchers</a> is pencil checkers, <a href=\"/connect-sketch\">Connect Sketch</a> is four in a row, and <a href=\"/pencil-pool\">Pencil Pool</a> uses a pencil cue in a colored-ball 8-ball match.</p></article><article class=\"guide-card\"><h3>Draw or flick your way to a win</h3><p><a href=\"/guess-my-doodle\">Guess My Doodle</a> sends a drawing for someone else to solve. <a href=\"/doodle-kick\">Doodle Kick</a> is turn-based flick soccer; first to three goals wins.</p></article></div><p class=\"guide-more\">Read our <a href=\"/news/versus-games\">guide to playing together</a> or explore the <a href=\"/news/which-sketchpad-game\">game chooser</a>.</p></section>"
}

def genre_page(genre):
    gp = GENRE_PAGES[genre]
    games = sorted((g for g in GAMES if g["genre"] == genre), key=lambda g: g["name"].lower())
    base = SITE["url"].rstrip("/")
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": gp["title"], "description": gp["meta"], "url": f'{base}/{gp["slug"]}',
          "isPartOf": {"@type": "WebSite", "name": SITE["name"], "url": base + "/"},
          "mainEntity": {"@type": "ItemList", "numberOfItems": len(games), "itemListElement": [
              {"@type": "ListItem", "position": i + 1, "name": g["name"], "url": f'{base}/{g["slug"]}'} for i, g in enumerate(games)]}}
    others = "".join(f'<a class="btn small" href="{x["slug"]}.html">{E(k)} games</a> ' for k, x in GENRE_PAGES.items() if k != genre and any(g["genre"] == k for g in GAMES))
    body = f'''<div class="wrap">
<div class="crumbs"><a href="index.html">All games</a> / {E(genre)}</div>
<div class="homehead"><h1>{E(gp["title"])}</h1>{"".join(f"<p>{E(x)}</p>" for x in gp["intro"])}</div>
{GENRE_GUIDES.get(genre, "")}
<section class="shelf"><h2 class="sec">{len(games)} {E(genre.lower())} games</h2><div class="grid">{"".join(card(g) for g in games)}</div></section>
<section class="prose"><h2>More kinds of games</h2><p>{others}<a class="btn small" href="index.html#games-head">All {len(GAMES)} games</a></p></section>
</div>
<script type="application/ld+json">{json.dumps(ld)}</script>'''
    return page(f'{gp["title"]} | {SITE["name"]}', gp["meta"], body, "games", canonical=gp["slug"], arc={"page": "genre", "slug": gp["slug"]}, show_ads=True)

def genre_links(rel=""):
    """Plain links to the genre pages, so crawlers (and people without JavaScript) can reach them from the home page."""
    return '<p class="genrelinks">Browse: ' + " · ".join(f'<a href="{rel}{x["slug"]}.html">{E(k)} games</a>' for k, x in GENRE_PAGES.items() if any(g["genre"] == k for g in GAMES)) + "</p>"

def home(full=True):
    genres = sorted({g["genre"] for g in GAMES})
    originals = [BY_SLUG[slug] for slug in SITE["originals"]]
    original_slugs = set(SITE["originals"])
    other_games = sorted((g for g in GAMES if g["slug"] not in original_slugs), key=lambda g: g["name"].lower())
    chips = '<button class="chip" type="button" data-f="all" aria-pressed="true">All games</button>' + "".join(
        f'<button class="chip" type="button" data-f="{E(x)}" aria-pressed="false">{E(x)}</button>' for x in genres)
    also = ""
    if SITE.get("also"):
        a = SITE["also"]
        also = f'<div class="also"><p>{E(a["text"])}</p><a class="btn small" href="{E(a["url"])}" rel="noopener">{E(a["cta"])}</a></div>'
    body = f'''<div class="wrap">
<div class="homehead"><h1>{E(SITE["headline"])}</h1><p>{E(SITE["intro"])}</p></div>
{book_shelf()}
<section class="shelf" aria-labelledby="games-head"><h2 class="shelfhead" id="games-head">Games</h2>
<div class="chips" role="group" aria-label="Filter games" hidden>{chips}</div>
{genre_links()}
<section class="row" id="row-keep" hidden><h2 class="sec">Keep Playing</h2><div class="strip"></div></section>
<section class="row" id="row-mine" hidden><h2 class="sec">Your Games with Friends</h2><div class="strip"></div></section>
<section class="row" id="row-originals" data-on="1" aria-labelledby="originals-title"><h2 class="sec" id="originals-title">Only on Sketchpad</h2><div class="strip">{"".join(card(g) for g in originals)}</div></section>
<section class="row" id="row-new" hidden><h2 class="sec">New This Week</h2><div class="strip"></div></section>
<section class="row" id="row-all" hidden><h2 class="sec">All-Time Favorites</h2><div class="strip"></div></section>
<section class="row" id="row-recent" hidden><h2 class="sec">Recent Favorites</h2><div class="strip"></div></section>
<section class="row" id="row-picks" hidden><h2 class="sec">Our Picks</h2><div class="strip"></div></section>
{"".join(f'<section class="row" id="row-genre-{E(x.lower())}" hidden><h2 class="sec">{E(x)} Games</h2><div class="strip"></div></section>' for x in genres)}
<section class="row" id="row-rest"><h2 class="sec" hidden>More Games</h2><div class="grid" id="grid">{"".join(card(g) for g in other_games)}</div></section>
</section>
{also}
<section class="editor-guide" aria-labelledby="pick-a-game"><h2 id="pick-a-game">Not sure which doodle to play?</h2><p>The notebook is full of different games. Start with a mood, then open a game page for the rules and controls.</p><div class="guide-grid"><article class="guide-card"><h3>Think for a while</h3><p>Use pencil notes in <a href="/doodle-doku">Doodle Doku</a> or uncover safe squares in <a href="/blot-sweeper">Blot Sweeper</a>.</p></article><article class="guide-card"><h3>Take a quick turn</h3><p>Try a precision shot in <a href="/doodle-darts">Doodle Darts</a> or a mini-golf hole in <a href="/pencil-putt">Pencil Putt</a>.</p></article><article class="guide-card"><h3>Play with someone</h3><p>Close boxes in <a href="/box-doodles">Box Doodles</a> or draw something to guess in <a href="/guess-my-doodle">Guess My Doodle</a>.</p></article><article class="guide-card"><h3>Work with words</h3><p>Search the graph-paper grid in <a href="/sketch-search">Sketch Search</a> or try a word chain in <a href="/letter-links">Letter Links</a>.</p></article></div><p class="guide-more">Read the <a href="/news/which-sketchpad-game">full guide to choosing your next game</a> or explore <a href="/puzzle-games">puzzles</a>, <a href="/word-games">word games</a>, <a href="/arcade-games">arcade games</a> and <a href="/versus-games">versus games</a>.</p></section>
{home_outro()}
</div>
<script>
/* Originals are visible in the HTML. Without JavaScript the remaining games appear A to Z.
   New This Week: up to 8 games added in the last 7 days, newest first. They skip the favorites rows that week,
   so brand-new games get a fair spotlight and older games compete on play counts.
   All-Time Favorites: most plays ever. Recent Favorites: most plays in the last 30 days, not already above.
   Our Picks: the site's picks list. Then one row per genre. More Games: anything left, A to Z. Each game appears once. */
(()=>{{
  const ROW_MAX=8,NEW_DAYS=7;let filter="all";
  const grid=document.getElementById("grid");
  const originals=document.getElementById("row-originals");
  const featured=[...originals.querySelectorAll(".card")];
  const cards=new Map([...featured,...grid.children].map(c=>[c.dataset.slug,c]));
  const taken=new Set(featured.map(c=>c.dataset.slug)),rows={{originals}};
  document.querySelector(".chips").hidden=false;
  ["new","all","recent","picks"].forEach(k=>rows[k]=document.getElementById("row-"+k));
  const GENRES={json.dumps(genres)};GENRES.forEach(x=>rows["genre-"+x.toLowerCase()]=document.getElementById("row-genre-"+x.toLowerCase()));
  const PICKS={json.dumps(SITE.get("picks",[]))};
  const restHead=document.querySelector("#row-rest h2");
  function fill(k,slugs){{const strip=rows[k].querySelector(".strip");
    slugs.forEach(s=>{{taken.add(s);strip.appendChild(cards.get(s))}});
    if(slugs.length){{rows[k].dataset.on="1";rows[k].hidden=false}}}}
  const t=new Date(),today=new Date(t.getFullYear(),t.getMonth(),t.getDate());
  const age=s=>{{const [y,m,d]=(cards.get(s).dataset.added||"1970-01-01").split("-").map(Number);return (today-new Date(y,m-1,d))/864e5}};
  fill("new",[...cards.keys()].filter(s=>!taken.has(s)&&age(s)<NEW_DAYS).sort((a,b)=>age(a)-age(b)).slice(0,ROW_MAX));
  // the rest of the rows: Our Picks, then one row per genre (A to Z), each game once; filled now and again once the counts arrive
  function fillRest(){{
    fill("picks",PICKS.filter(s=>cards.has(s)&&!taken.has(s)));
    GENRES.forEach(x=>fill("genre-"+x.toLowerCase(),[...cards.keys()].filter(s=>!taken.has(s)&&cards.get(s).dataset.genre===x).sort((a,b)=>cards.get(a).title.localeCompare(cards.get(b).title))));
  }}
  fillRest();applyFilter();
  fetch("/api/rank").then(r=>r.ok?r.json():null).catch(()=>null).then(d=>{{
    if(!d)return;
    // favorites take their games back out of the picks and genre rows
    ["picks",...GENRES.map(x=>"genre-"+x.toLowerCase())].forEach(k=>{{const r=rows[k];r.querySelectorAll(".card").forEach(c=>{{taken.delete(c.dataset.slug);grid.appendChild(c)}});delete r.dataset.on;r.hidden=true}});
    const pick=list=>(list||[]).map(x=>x.slug).filter(s=>cards.has(s)&&!taken.has(s)).slice(0,ROW_MAX);
    fill("all",pick(d.allTime));fill("recent",pick(d.recent));fillRest();applyFilter();
  }});
  function applyFilter(){{
    cards.forEach(c=>{{c.hidden=!(filter==="all"||c.dataset.genre===filter)}});
    Object.values(rows).forEach(r=>{{if(r.dataset.on)r.hidden=!r.querySelector(".card:not([hidden])")}});
    restHead.hidden=!Object.values(rows).some(r=>r.dataset.on)||!grid.querySelector(".card:not([hidden])");
  }}
  // Your Games with Friends: invite-a-friend games saved on this device, newest first, with whose turn it is.
  (()=>{{const O=window.SA_ONLINE;if(!O)return;let mine=[];try{{mine=JSON.parse(localStorage.getItem("sa-online-games")||"[]")}}catch(e){{}}
    if(!mine.length)return;const h={{"Content-Type":"application/json",apikey:O.key}};if(/^eyJ/.test(O.key))h.Authorization="Bearer "+O.key;
    fetch(O.url.replace(/[/]$/,"")+"/rest/v1/rpc/vs_list",{{method:"POST",headers:h,body:JSON.stringify({{p_codes:mine.map(x=>x.code)}})}})
    .then(r=>r.ok?r.json():null).catch(()=>null).then(list=>{{if(!list)return;const by={{}};list.forEach(g=>by[g.code]=g);
      const keep=mine.filter(x=>by[x.code]&&(by[x.code].status!=="done"||Date.now()-new Date(by[x.code].updated_at)<7*864e5));
      try{{localStorage.setItem("sa-online-games",JSON.stringify(keep))}}catch(e){{}}
      const rank=x=>{{const g=by[x.code];return g.status==="done"?2:g.turn===x.seat?0:1}};
      const row=document.getElementById("row-mine"),strip=row.querySelector(".strip");
      keep.sort((a,b)=>rank(a)-rank(b)).slice(0,ROW_MAX).forEach(x=>{{const g=by[x.code];const c=cards.get(x.game);if(!c)return;
        const t=g.status==="done"?(g.winner===-1?"Draw":g.winner===x.seat?"You won!":"Friend won"):g.turn===x.seat?"Your turn!":g.status==="waiting"?"Waiting for friend":"Friend's turn";
        const a=document.createElement("a");a.className="card mine";a.href="play/"+x.game+"?game="+x.code;a.title=x.name+": "+t;
        a.innerHTML='<img class="thumb" src="img/t/'+x.game+'.webp" alt="" loading="lazy" width="400" height="400"><div class="body"><span class="tag '+(t==="Your turn!"?"versus":"")+'"></span></div>';
        a.querySelector(".tag").textContent=t;strip.appendChild(a)}});
      if(strip.children.length){{row.hidden=false}}}})}})();
  document.querySelectorAll(".chip").forEach(b=>b.addEventListener("click",()=>{{
    filter=b.dataset.f;document.querySelectorAll(".chip").forEach(x=>x.setAttribute("aria-pressed",String(x===b)));applyFilter();
  }}));
}})();
</script>'''
    base = SITE["url"].rstrip("/")
    site_ld = [{"@context": "https://schema.org", "@type": "WebSite", "name": SITE["name"], "url": base + "/", "description": SITE["description"], "inLanguage": "en",
                "publisher": {"@type": "Organization", "name": SITE["owner"], "url": base + "/", "logo": f"{base}/brand/icon-192.png"}},
               {"@context": "https://schema.org", "@type": "Organization", "name": SITE["name"], "legalName": SITE["owner"], "url": base + "/", "logo": f"{base}/brand/icon-192.png",
                "address": {"@type": "PostalAddress", "addressLocality": "Pensacola", "addressRegion": "FL", "addressCountry": "US"}}]
    body += "".join(f'<script type="application/ld+json">{json.dumps(x)}</script>' for x in site_ld)
    return page(f'{SITE["name"]}: Free Online Games Drawn in Pencil', SITE["description"], body, "games", full, canonical="", extra_head='<style>[hidden]{display:none!important}</style>\n' + online_js(), arc={"page": "home"}, show_ads=True)

GAME_LINK_JS = """<script>(()=>{const m=location.search.match(/[?&]game=([A-Za-z0-9]{4,10})/);if(m)location.replace('play/SLUG?game='+m[1])})();</script>"""

DAILY_LINK_JS = """<script>if(new URLSearchParams(location.search).has("daily")) location.replace("/play/four-in-a-frame?daily");</script>"""

def twin_panel(g):
    """A link to the same game on the sister site (games.json "twin" holds its slug there)."""
    sis = SITE.get("sister")
    if not (sis and g.get("twin")) or g.get("twin_retired"): return ""
    return (f'<aside class="also twin"><p>Like {E(g["name"])}? Play the painted, full-colour version at {E(sis["name"])}.</p>'
            f'<a class="btn small" href="{E(sis["url"].rstrip("/"))}/{E(g["twin"])}" rel="noopener" data-arc-twin>Play it at {E(sis["short"])}</a></aside>')

def detail(g):
    others = related(g)
    base = SITE["url"].rstrip("/")
    multiplayer = g["genre"] == "Versus" or g.get("online")
    ld = {"@context": "https://schema.org", "@type": "VideoGame", "name": g["name"], "description": g["lead"], "url": f'{base}/{g["slug"]}',
          "image": f'{base}/img/{g["slug"]}.jpg', "genre": g["genre"], "gamePlatform": ["Web browser", "Mobile web"],
          "playMode": g.get("play_modes", ["MultiPlayer", "SinglePlayer"] if multiplayer else "SinglePlayer"), "inLanguage": "en",
          "applicationCategory": "Game", "operatingSystem": "Any", "isAccessibleForFree": True,
          "publisher": {"@type": "Organization", "name": SITE["owner"], "url": base}}
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Games", "item": base + "/"},
        {"@type": "ListItem", "position": 2, "name": f'{g["genre"]} games', "item": f'{base}/{GENRE_PAGES[g["genre"]]["slug"]}'},
        {"@type": "ListItem", "position": 3, "name": g["name"], "item": f'{base}/{g["slug"]}'}]}
    li = lambda xs: "".join(f"<li>{E(x)}</li>" for x in xs)
    play = E(g["play_url"]) if g.get("play_url") else f'play/{g["slug"]}.html'
    ext = ' rel="noopener" data-count' if g.get("play_url") else ""
    controls = f'<section class="panel"><h2>Controls</h2><ul>{li(g["controls"])}</ul></section>' if g.get("controls") else ""
    guide_title = E(g.get("guide_title", "About " + g["name"]))
    figure = ""
    if image := g.get("guide_image"):
        figure = (f'<figure><img src="{E(image["src"])}" alt="{E(image["alt"])}" '
                  f'width="{image["width"]}" height="{image["height"]}" loading="lazy">'
                  f'<figcaption>{E(image["caption"])}</figcaption></figure>')
    # Twins keep their walkthrough in "about" under guide_title. Games with a separate "guide"
    # get that as the walkthrough, followed by a plain "About <name>" panel.
    paragraphs = "".join(f"<p>{E(x)}</p>" for x in g.get("guide") or g.get("about", []))
    guide_layout = ' class="illustrated-guide"' if figure else ""
    about = (f'<section class="panel about" id="strategy"><h2>{guide_title}</h2>'
             f'<div{guide_layout}>{figure}<div>{paragraphs}</div></div></section>') if paragraphs else ""
    if g.get("guide") and g.get("about"):
        about += (f'<section class="panel about"><h2>About {E(g["name"])}</h2>'
                  f'{"".join(f"<p>{E(x)}</p>" for x in g["about"])}</section>')
    jump_link = f'<a class="guide-jump" href="#strategy">{guide_title}</a>' if g.get("guide_title") else ""
    body = f'''<div class="wrap">
<div class="crumbs"><a href="index.html">All games</a> / <a href="{GENRE_PAGES[g["genre"]]["slug"]}.html">{E(g["genre"])} games</a></div>
<div class="hero">
  <div class="cover"><img src="img/{g["slug"]}.jpg" alt="{E(g["name"])} cover art" width="640" height="640" fetchpriority="high"><a class="btn" href="{play}"{ext}>Play now</a></div>
  <div class="info">
    <span class="tag {g["genre"].lower()}">{E(g["genre"])}</span>
    <h1>{E(g["name"])}</h1>
    <p class="lead">{E(g["lead"])}</p>
    <ul class="facts">{li(g["facts"])}</ul>
    <div class="btnrow"><a class="btn" href="{play}"{ext}>Play {E(g["name"])}</a>{jump_link}</div>
  </div>
</div>
<div class="cols">
  <section class="panel"><h2>How to play</h2><ol>{li(g["how"])}</ol></section>
  {controls}
  <section class="panel"><h2>{E(g.get("tips_title", "Tips"))}</h2><ul>{li(g["tips"])}</ul></section>
</div>
{about}
{book_card(kicker="Sketchpad Arcade Coloring Books", heading=f"Color {g['name']} yourself", g=g)}
{twin_panel(g)}
<section><h2 class="sec">If you like {E(g["name"])}, try these</h2><div class="grid">{"".join(card(o, " data-arc-rel") for o in others)}</div>
<p class="allgames"><a class="btn small" href="index.html#games-head">See all {len(GAMES)} games</a></p></section>
</div>
<script type="application/ld+json">{json.dumps(ld)}</script>
<script type="application/ld+json">{json.dumps(crumbs)}</script>
{count_js(g["slug"], False) if g.get("play_url") else ""}
{GAME_LINK_JS.replace('SLUG', g['slug']) if g['slug'] in ONLINE_GAMES else ''}
{DAILY_LINK_JS if g['slug'] == 'four-in-a-frame' else ''}'''
    return page(g.get("title") or f'{g["name"]}: play free online | {SITE["name"]}', g["meta"], body, "games", canonical=g["slug"], share=game_share(g),
                extra_head=(f'<meta property="og:image" content="{base}/img/{g["slug"]}.jpg">\n<meta property="og:image:width" content="640">\n'
                            f'<meta property="og:image:height" content="640">\n<meta property="og:image:alt" content="{E(g["name"])} cover art">\n'),
                arc={"page": "game", "slug": g["slug"]}, show_ads=True)

POSTS = json.loads((ROOT / "posts.json").read_text())["posts"] if (ROOT / "posts.json").exists() else []
POSTS.sort(key=lambda x: x["date"], reverse=True)
BY_SLUG = {g["slug"]: g for g in GAMES}

def nice_date(d):
    import datetime
    return datetime.date.fromisoformat(d).strftime("%B %-d, %Y")

def gamelinks(text, rel=""):
    """Turn {{slug}} into a link to that game's page (plain name if the slug isn't on the site)."""
    def sub(m):
        g = BY_SLUG.get(m.group(1))
        return f'<a href="{rel}{g["slug"]}.html">{E(g["name"])}</a>' if g else E(m.group(1))
    return re.sub(r"\{\{([a-z0-9-]+)\}\}", sub, E(text))

def home_outro():
    n = len(GAMES)
    genres = sorted({g["genre"] for g in GAMES})
    latest = POSTS[:3]
    news = "".join(f'<li><a href="news/{E(x["slug"])}.html">{E(x["title"])}</a> <span class="date">{E(nice_date(x["date"]))}</span></li>' for x in latest)
    sis = SITE.get("sister", {})
    return f"""<section class="prose homeabout">
<h2>What is {E(SITE["name"])}?</h2>
<p>{E(SITE["name"])} is a collection of {n} free, original browser games hand-drawn in pencil like the back pages of a notebook, made by {E(SITE["owner"])}, a small independent studio in {E(SITE.get("location", "Pensacola, Florida"))}. Everything here is built to be played in a browser on a phone, tablet or computer, with nothing to install and no account to make. Solo scores are saved in your browser. Invited friends share a match through an invitation link.</p>
<p>The games fall into {len(genres)} groups: {", ".join(E(x) for x in genres)}. Arcade games are the quick ones about timing and reflexes, puzzle games are about thinking a few moves ahead, and word games are about spelling, guessing and sorting. Each game has its own page with a short guide on how to play, the controls, a few tips and pointers for your next round, so you can see what a game is like before you press play.</p>
<p>Most of the games began as pencil-sketch twins of the painted games on our sister site, <a href="{E(sis.get("url", "#"))}" rel="noopener">{E(sis.get("name", "Beach Day Arcade"))}</a>, and the site has started adding games of its own: sudoku, minesweeper, code-breaking and two-player games you play with a friend by text. The first question about every game is whether we would keep playing it after the first five minutes, and every game stays clean: no gore, no gambling mechanics and no chat with strangers. You can read the full list on the <a href="about.html">About page</a>, and see how a game gets from an idea to the New This Week row in <a href="news/how-we-choose-games.html">how we choose games</a>.</p>
<h2>Why Sketchpad looks like a notebook</h2>
<p>Our game covers are meant to look like pages from a well-used sketchbook: graphite construction strokes, textured coloured-pencil shading, a warm cream page and a hand-lettered title. The play pieces keep the same pencil character without putting a spiral notebook edge over the game board. For a bright, painted seaside look, our sister site <a href="{E(sis.get("url", "#"))}" rel="noopener">{E(sis.get("name", "Beach Day Arcade"))}</a> offers a different atmosphere. This site also has notebook originals such as Doodle Doku, Blot Sweeper and games for two players.</p>
<h2>Latest from the studio</h2>
<ul class="newslist">{news}</ul>
<p><a href="news.html">All news and updates</a></p>
</section>"""

def about():
    n = len(GAMES)
    sis = SITE.get("sister", {})
    body = f"""<div class="wrap prose">
<h1>About {E(SITE["name"])}</h1>
<p>{E(SITE["name"])} is a collection of {n} free browser games made by {E(SITE["owner"])}, a small independent studio in {E(SITE.get("location", "Pensacola, Florida"))}. Every game is drawn like a doodle in the back of a notebook: dark pencil outlines on paper, with coloured pencil inside. They are built for a five-minute break between classes or a long evening with a puzzle, and to be pleasant to look at while you do it. The site opened on {E(nice_date(min(g["added"] for g in GAMES)))}.</p>
<h2>Who makes it</h2>
<p>{E(SITE["name"])} is run by a graphic designer of twenty years who makes games in the evenings. The site grew out of <a href="{E(sis.get("url", "#"))}" rel="noopener">{E(sis.get("name", "Beach Day Arcade"))}</a>, our site of bright, painted beach games. We redrew one of them in pencil, as if someone had copied it into a sketchbook, liked it so much that we wanted a whole site that looked that way, and here it is. Most games here started as sketch twins of a Beach Day game, and the site has begun adding original games of its own.</p>
<h2>What you can expect</h2>
<ul><li>Games that run in your browser on a phone, tablet or computer, with nothing to install.</li>
<li>No account needed. Solo scores stay in your browser. Online matches save the shared board so friends can take turns on separate devices.</li>
<li>Clean games: no gore, no gambling mechanics and no chat with strangers.</li>
<li>Notebook characters and pencil-style artwork. Sketch with Friends checks plays against a filtered US English dictionary from SCOWL.</li>
<li>A short guide on every game page: how to play, the controls, a few tips and pointers for your next round.</li>
<li>New games added regularly. The New This Week row on the home page shows what just arrived.</li></ul>
<h2>Find your kind of game</h2>
<p>For quiet concentration, start with <a href="/doodle-doku">Doodle Doku</a> or <a href="/ink-jars">Ink Jars</a>. For fast reflexes, try <a href="/sketch-sprint">Sketch Sprint</a> or <a href="/pencil-patrol">Pencil Patrol</a>. To take turns with someone, visit <a href="/versus-games">Versus Games</a>. Our <a href="/news/which-sketchpad-game">game chooser</a> offers more suggestions, and every game page explains how to play before opening the game.</p>
<h2>How a game gets here</h2>
<p>New games start on a private preview where we play them ourselves for a few days. Most get changes, some get sent back, and the ones that stick around get their own pencil cover before they go live. We write about the ones that make it, and the thinking behind them, on the <a href="news.html">news page</a>.</p>
<h2>Ads</h2>
<p>The games are free to play. Ads may appear on game guides, collections and studio articles. The game itself, including its results screen, stays ad-free. Our <a href="privacy.html">privacy policy</a> explains what that means for you.</p>
<h2>Contact</h2>
<p>{E(SITE["contact_text"])} There is more on the <a href="contact.html">contact page</a>.</p>
</div>"""
    return page(f'About | {SITE["name"]}', f'About {SITE["name"]}: who makes these free hand-drawn sketchbook games, the rules every game follows and how to get in touch.', body, "about", canonical="about")

def contact():
    email = SITE.get("contact_email", "hello@sketchpadarcade.com")
    sis = SITE.get("sister", {})
    body = f"""<div class="wrap prose">
<h1>Contact</h1>
<p>We read every message. The best way to reach {E(SITE["name"])} is by email at <a href="mailto:{E(email)}">{E(email)}</a>.</p>
<h2>Found a bug?</h2>
<p>Tell us which game, what device and browser you were using, and what happened. A screenshot or a short screen recording helps a lot. We usually fix game-breaking bugs within a few days.</p>
<h2>Have an idea for a game?</h2>
<p>We would love to hear it. Most of the games on the site started as a one-line idea, and some of the best ones were suggested by players.</p>
<h2>Something not right?</h2>
<p>If you spotted something on the site you think should not be here, please let us know and we will look into it right away.</p>
<h2>Business and press</h2>
<p>For partnership, licensing, press or advertising questions, use the same address with a short note about what you have in mind. {E(SITE["name"])} is owned by {E(SITE["owner"])}, {E(SITE.get("location", "Pensacola, Florida"))}.</p>
<h2>Elsewhere</h2>
<p>The painted, full-colour originals of most of these games live at <a href="{E(sis.get("url", "#"))}" rel="noopener">{E(sis.get("name", "Beach Day Arcade"))}</a>, and we post short gameplay clips on YouTube at <a href="https://www.youtube.com/@BeachDayArcade" rel="noopener">@BeachDayArcade</a>.</p>
</div>"""
    return page(f'Contact | {SITE["name"]}', f'How to reach {SITE["name"]} about bugs, game ideas or business inquiries.', body, "contact", canonical="contact")

def terms():
    body = f"""<div class="wrap prose">
<h1>Terms of use</h1>
<p><strong>Last updated:</strong> {E(SITE.get("terms_date", SITE["policy_date"]))}</p>
<p>Welcome to {E(SITE["name"])}, a website operated by {E(SITE["owner"])} ("we"). By using this site and playing the games on it, you agree to these terms. They are short because the site is simple.</p>
<h2>Using the games</h2>
<p>The games are free for personal, non-commercial use. You may play them as much as you like, share links to them, and record or stream your own play. You may not copy the games, their code, art, characters or text to other websites or apps, sell them, or present them as your own.</p>
<h2>Our content</h2>
<p>The original games, characters, artwork and writing by {E(SITE["owner"])} are protected by copyright. Sketch with Friends also uses a word list adapted from the SCOWL US English dictionary. {E(SITE["name"])} and the game names are our trademarks. Game mechanics and genres are not ours to claim, and we make no such claim.</p>
<h2>Accounts and saved data</h2>
<p>There are no accounts. Scores, progress and settings are stored in your own browser. Clearing your browser's site data removes them, and we cannot restore them.</p>
<h2>Ads and links</h2>
<p>We may show ads to keep the games free, and we link to a small number of other sites, including our sister site. We are not responsible for the content of third-party sites or ads, and a link does not mean we endorse what is on the other side of it.</p>
<h2>No warranty</h2>
<p>The site and games are provided as they are. We work hard to keep them bug-free and available, but we cannot promise that they will always work on every device or browser, and we are not liable for any loss arising from your use of the site. Where the law does not allow that limitation, our liability is limited to the fullest extent it does allow.</p>
<h2>Changes</h2>
<p>We may update these terms from time to time. The date at the top shows when they last changed. Continuing to use the site after a change means you accept the new terms.</p>
<h2>Contact</h2>
<p>{E(SITE["contact_text"])}</p>
</div>"""
    return page(f'Terms of use | {SITE["name"]}', f'The terms for playing the free games on {SITE["name"]}.', body, "terms", canonical="terms")

def post_body(x, rel):
    out = []
    for para in x["body"]:
        if para.startswith("## "):
            out.append(f"<h2>{E(para[3:])}</h2>")
        else:
            out.append(f"<p>{gamelinks(para, rel)}</p>")
    return "".join(out)

def post(x):
    rel = "../"
    body = f"""<div class="wrap prose">
<div class="crumbs"><a href="{rel}index.html">All games</a> / <a href="{rel}news.html">News</a></div>
<h1>{E(x["title"])}</h1>
<p class="date">{E(nice_date(x["date"]))}</p>
{post_body(x, rel)}
<p class="backlink"><a href="{rel}news.html">More news</a> · <a href="{rel}index.html">All games</a></p>
</div>
<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@type": "BlogPosting", "headline": x["title"], "datePublished": x["date"], "description": x["summary"], "author": {"@type": "Organization", "name": SITE["owner"]}, "publisher": {"@type": "Organization", "name": SITE["name"]}})}</script>"""
    return page(f'{x["title"]} | {SITE["name"]}', x["summary"], body, "news", canonical=f'news/{x["slug"]}', rel=rel, show_ads=True,
                share=share_attrs(f'{SITE.get("url", "").rstrip("/")}/news/{x["slug"]}', x["title"], x["summary"]))

def news():
    items = "".join(f"""<li><h2><a href="news/{E(x["slug"])}.html">{E(x["title"])}</a></h2><p class="date">{E(nice_date(x["date"]))}</p><p>{E(x["summary"])}</p></li>""" for x in POSTS)
    body = f"""<div class="wrap prose">
<h1>News and updates</h1>
<p>What is new on {E(SITE["name"])}: new games, what changed in old ones, and notes from the studio on how the games get drawn.</p>
<ul class="newsindex">{items}</ul>
</div>"""
    return page(f'News | {SITE["name"]}', f'New games, updates and notes from the {SITE["name"]} studio.', body, "news", canonical="news")

def not_found():
    body = f"""<div class="wrap prose">
<h1>That page got erased</h1>
<p>We could not find the page you were looking for. It may have moved, or the link may have a typo in it.</p>
<p><a class="btn" href="index.html">All games</a></p>
<p>Or try one of these: {", ".join(f'<a href="{E(g["slug"])}.html">{E(g["name"])}</a>' for g in GAMES[:6])}.</p>
</div>"""
    return page(f'Page not found | {SITE["name"]}', "That page could not be found.", body, extra_head='<meta name="robots" content="noindex">\n')

AMAZON_PRIVACY = f"""<h2>Amazon Associates</h2>
<p>{E(SITE["name"])} is a participant in the Amazon Services LLC Associates Program, an affiliate advertising program designed to provide a means for sites to earn advertising fees by advertising and linking to Amazon.com. Links to our books on Amazon are affiliate links: as an Amazon Associate I earn from qualifying purchases. Amazon may set cookies when you follow one of these links.</p>"""

def privacy():
    body = f'''<div class="wrap prose">
<h1>Privacy policy</h1>
<p><strong>Last updated:</strong> {E(SITE["policy_date"])}</p>
<p>This policy explains what information {E(SITE["name"])} ("we") collects when you visit this site and play our games.</p>
<h2>Information stored on your device</h2>
<p>Our games save settings and progress, such as your best score, current level and sound preference, in your browser's local storage, along with the games you played most recently so the home page can show them in a Keep Playing row. You can clear these local saves by clearing your browser's site data.</p>
<h2>Matches with an invited friend</h2>
<p>When you create or join an online match, the game stores the match code, board state and turns on our game server so both players can resume their match. In Guess My Doodle, this includes the drawing you send. Your browser keeps the information it uses to rejoin the match.</p>
<h2>Accounts</h2>
<p>You do not need an account to play, and we do not ask for your name, email address or other personal details to use the games.</p>
<h2>Advertising and analytics</h2>
<p>We may show ads provided by Google AdSense or by game-platform partners to keep the games free. These providers may use cookies or similar technologies to serve and measure ads. Google's use of advertising cookies enables it and its partners to serve ads based on visits to this and other sites. You can manage personalized advertising at <a href="https://www.google.com/settings/ads" rel="noopener">google.com/settings/ads</a>, and you can learn how Google uses information at <a href="https://policies.google.com/technologies/partner-sites" rel="noopener">policies.google.com/technologies/partner-sites</a>. To see which games people enjoy, we count activity such as a game page being opened or a game being started, finished or replayed, and links to our books being followed. These are anonymous totals per game: they contain no name, account, cookie or ID, and are not linked to you or your device. We also use Vercel Web Analytics, which counts page visits without cookies.</p>
{AMAZON_PRIVACY if BOOKS else ""}
<h2>Children</h2>
<p>{E(SITE["name"])} is made for a general audience of teens and adults and is not directed to children under 13. We do not knowingly collect personal information from children under 13. If you believe a child has provided personal information to us, please contact us and we will delete it. For younger players, our sister site <a href="{E(SITE.get("sister", {}).get("url", "#"))}" rel="noopener">{E(SITE.get("sister", {}).get("name", "Beach Day Arcade"))}</a> is made for families.</p>
<h2>Changes</h2>
<p>We may update this policy from time to time. The date at the top shows when it last changed.</p>
<h2>Contact</h2>
<p>{E(SITE["contact_text"])}</p>
</div>'''
    return page(f'Privacy policy | {SITE["name"]}', f'How {SITE["name"]} handles your information.', body, canonical="privacy")

LOGO_SVG = '<svg viewBox="0 0 40 40" aria-hidden="true" fill="none" stroke="#2e2e33" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M8 32l3-9L27 7l6 6-16 16z"/><path d="M11 23l6 6"/><path d="M27 7l6 6"/><path d="M8 32l9-3"/><path d="M24 10l6 6" stroke-width="1.6"/></svg>'
SISTER_ICON = '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><circle cx="16.5" cy="7" r="3"/><path d="M2 15c2.5 0 2.5-2 5-2s2.5 2 5 2 2.5-2 5-2 2.5 2 5 2"/><path d="M2 19.5c2.5 0 2.5-2 5-2s2.5 2 5 2 2.5-2 5-2 2.5 2 5 2"/></svg>'
HOME_ICON = '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 11.5 12 4l9 7.5"/><path d="M5.5 9.5V20h5v-5.5h3V20h5V9.5"/></svg>'
SHARE_ICON = '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v12"/><path d="M7.5 7.5 12 3l4.5 4.5"/><path d="M5 12v6.5A2.5 2.5 0 0 0 7.5 21h9a2.5 2.5 0 0 0 2.5-2.5V12"/></svg>'
SHARE_CSS = """<style>
.bda-sheet{position:fixed;inset:0;z-index:9999;display:flex;align-items:flex-end;justify-content:center;background:rgba(46,46,51,.45);padding:16px;font-family:"Patrick Hand","Comic Sans MS",cursive}
@media (min-width:600px){.bda-sheet{align-items:center}}
.bda-sheet[hidden]{display:none!important}
.bda-card{width:100%;max-width:380px;background:#f6f3ea;color:#2e2e33;border:2px solid #2e2e33;border-radius:255px 15px 225px 15px/15px 225px 15px 255px;padding:18px 16px 14px;box-shadow:4px 4px 0 #55555c}
.bda-card h2{margin:0 0 4px;font:400 1.3rem/1.2 "Gloria Hallelujah","Comic Sans MS",cursive;color:#2e2e33}
.bda-card .u{margin:0 0 12px;font-size:.9rem;color:#7a7a80;overflow-wrap:anywhere}
.bda-opts{display:grid;grid-template-columns:repeat(5,1fr);gap:6px}
.bda-opts a,.bda-opts button{appearance:none;border:0;background:none;cursor:pointer;display:flex;flex-direction:column;align-items:center;gap:6px;color:#2e2e33;text-decoration:none;font:400 .85rem "Patrick Hand","Comic Sans MS",cursive;padding:4px 0;border-radius:12px}
.bda-opts i{display:grid;place-items:center;width:46px;height:46px;border-radius:50%;border:2px solid #2e2e33;font:800 1.05rem system-ui,sans-serif;font-style:normal;color:#fff}
.bda-opts a:focus-visible,.bda-opts button:focus-visible,.bda-x:focus-visible{outline:3px solid #2e2e33;outline-offset:2px}
.bda-x{appearance:none;border:2px solid #2e2e33;margin-top:12px;width:100%;padding:8px;border-radius:15px 255px 15px 225px/225px 15px 255px 15px;background:#f6f3ea;color:#2e2e33;font:400 1.05rem "Patrick Hand","Comic Sans MS",cursive;cursor:pointer}
.bda-toast{position:fixed;left:50%;bottom:28px;transform:translateX(-50%);z-index:10000;background:#2e2e33;color:#f6f3ea;font:400 1rem "Patrick Hand","Comic Sans MS",cursive;padding:10px 16px;border-radius:12px;box-shadow:0 8px 20px rgba(0,0,0,.3)}
.bda-toast[hidden]{display:none!important}
</style>"""
SHARE_JS = """<script>
(()=>{
  let sheet,toastEl,tt;
  const enc=encodeURIComponent;
  function toast(msg){if(!toastEl){toastEl=document.createElement('div');toastEl.className='bda-toast';toastEl.setAttribute('role','status');document.body.appendChild(toastEl)}
    toastEl.textContent=msg;toastEl.hidden=false;clearTimeout(tt);tt=setTimeout(()=>toastEl.hidden=true,2200)}
  async function copy(url){try{await navigator.clipboard.writeText(url);toast('Link copied')}catch(e){
    const ta=document.createElement('textarea');ta.value=url;ta.setAttribute('readonly','');ta.style.position='fixed';ta.style.opacity='0';document.body.appendChild(ta);ta.select();
    let ok=false;try{ok=document.execCommand('copy')}catch(_){}ta.remove();toast(ok?'Link copied':'Copy this link: '+url)}}
  function openSheet(d){
    if(!sheet){sheet=document.createElement('div');sheet.className='bda-sheet';sheet.hidden=true;sheet.setAttribute('role','dialog');sheet.setAttribute('aria-modal','true');sheet.setAttribute('aria-label','Share');
      sheet.addEventListener('click',e=>{if(e.target===sheet)sheet.hidden=true});document.addEventListener('keydown',e=>{if(e.key==='Escape'&&sheet)sheet.hidden=true});document.body.appendChild(sheet)}
    const msg=d.text+' '+d.url;
    sheet.innerHTML='<div class="bda-card"><h2></h2><p class="u"></p><div class="bda-opts">'+
      '<button type="button" data-a="copy"><i style="background:#0fa3b8">&#128279;</i>Copy link</button>'+
      '<a href="https://www.facebook.com/sharer/sharer.php?u='+enc(d.url)+'" target="_blank" rel="noopener"><i style="background:#1877f2">f</i>Facebook</a>'+
      '<a href="https://twitter.com/intent/tweet?text='+enc(d.text)+'&url='+enc(d.url)+'" target="_blank" rel="noopener"><i style="background:#111">X</i>X</a>'+
      '<a href="https://wa.me/?text='+enc(msg)+'" target="_blank" rel="noopener"><i style="background:#25d366">W</i>WhatsApp</a>'+
      '<a href="mailto:?subject='+enc(d.title)+'&body='+enc(msg)+'"><i style="background:#ff6f59">@</i>Email</a>'+
      '</div><button type="button" class="bda-x">Close</button></div>';
    sheet.querySelector('h2').textContent='Share '+d.title;sheet.querySelector('.u').textContent=d.url;
    sheet.querySelector('[data-a=copy]').onclick=()=>{copy(d.url);sheet.hidden=true};
    sheet.querySelector('.bda-x').onclick=()=>sheet.hidden=true;
    sheet.hidden=false;sheet.querySelector('[data-a=copy]').focus();
  }
  async function share(el){
    const d={url:el.dataset.shareUrl,title:el.dataset.shareTitle,text:el.dataset.shareText};
    try{if(window.va)window.va('event',{name:'Share',data:{page:d.title}})}catch(e){}
    const touch=matchMedia('(pointer:coarse)').matches;
    if(navigator.share&&touch){try{await navigator.share({title:d.title,text:d.text,url:d.url});return}catch(e){if(e&&e.name==='AbortError')return}}
    openSheet(d);
  }
  document.addEventListener('click',e=>{const el=e.target.closest('[data-share-url]');if(el){e.preventDefault();share(el)}});
})();
</script>"""

SCORE_SHARE = """<style>
.bda-scorebtn{appearance:none;cursor:pointer;display:flex;align-items:center;justify-content:center;gap:8px;margin:12px auto 0;padding:9px 18px 9px 14px;border:2px solid #2e2e33;border-radius:255px 15px 225px 15px/15px 225px 15px 255px;font:400 1.15rem/1 "Patrick Hand","Comic Sans MS",cursive;
  background:#f3e6b0;color:#2e2e33;box-shadow:3px 3px 0 #55555c;position:relative;transition:transform .12s}
.bda-scorebtn:active{transform:translate(2px,2px);box-shadow:1px 1px 0 #55555c}
.bda-scorebtn svg{width:18px;height:18px;flex:none}
.bda-scorebtn:focus-visible{outline:3px solid #2e2e33;outline-offset:3px}
.bda-scorebtn.float{position:fixed;left:50%;bottom:max(18px,env(safe-area-inset-bottom));transform:translateX(-50%);z-index:9000;margin:0}
.bda-scorebtn.float:active{transform:translate(-50%,2px)}
.bda-sc{position:fixed;inset:0;z-index:10001;display:grid;place-items:center;padding:16px;background:rgba(46,46,51,.5);font-family:"Patrick Hand","Comic Sans MS",cursive;overflow:auto}
.bda-sc[hidden]{display:none!important}
.bda-sc .in{width:100%;max-width:400px;background:#f6f3ea;border:2px solid #2e2e33;border-radius:255px 15px 225px 15px/15px 225px 15px 255px;padding:14px;box-shadow:4px 4px 0 #55555c;text-align:center}
.bda-sc img{display:block;width:100%;height:auto;border:2px solid #2e2e33;border-radius:12px;background:#f6f3ea;aspect-ratio:1}
.bda-sc .row{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:12px}
.bda-sc .row button,.bda-sc .row a{appearance:none;border:2px solid #2e2e33;cursor:pointer;border-radius:15px 255px 15px 225px/225px 15px 255px 15px;padding:9px 6px;font:400 1rem "Patrick Hand","Comic Sans MS",cursive;text-decoration:none;display:flex;align-items:center;justify-content:center;color:#2e2e33;background:#f6f3ea}
.bda-sc .go{background:#f3e6b0;box-shadow:2px 2px 0 #55555c}
.bda-sc .alt{background:#f6f3ea}
.bda-sc .x{appearance:none;border:0;margin-top:10px;width:100%;padding:9px;background:none;color:#7a7a80;font:400 1rem "Patrick Hand","Comic Sans MS",cursive;cursor:pointer}
.bda-sc button:focus-visible,.bda-sc a:focus-visible{outline:3px solid #2e2e33;outline-offset:2px}
</style>
<script>
/* Share-my-score card. A game calls BDA.shareScore({score, line, into, after, lead}) when a game ends:
   score = the number to brag about, line = optional extra like "Level 5" or "Advanced",
   into = the game-over card (element or selector) to put the button in, after = where in it; without into the button floats.
   lead replaces "I scored" (e.g. "I reached" with score "Level 12"). */
(()=>{
  const G=window.BDA_GAME||{},nf=n=>typeof n==='number'?n.toLocaleString('en-US'):String(n);
  const ICON='<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v12"/><path d="M7.5 7.5 12 3l4.5 4.5"/><path d="M5 12v6.5A2.5 2.5 0 0 0 7.5 21h9a2.5 2.5 0 0 0 2.5-2.5V12"/></svg>';
  let floatBtn=null,sheet=null,cur=null;
  const load=src=>new Promise(r=>{const i=new Image();i.onload=()=>r(i);i.onerror=()=>r(null);i.src=src});
  function rr(c,x,y,w,h,r){c.beginPath();c.moveTo(x+r,y);c.arcTo(x+w,y,x+w,y+h,r);c.arcTo(x+w,y+h,x,y+h,r);c.arcTo(x,y+h,x,y,r);c.arcTo(x,y,x+w,y,r);c.closePath()}
  function fitText(c,t,max,size,weight,fam){let s=size;do{c.font=weight+' '+s+'px '+fam;s-=2}while(c.measureText(t).width>max&&s>18);return c.font}
  async function makeCard(d){
    const F='"Gloria Hallelujah","Comic Sans MS",cursive',F2='"Patrick Hand","Comic Sans MS",cursive',INK='#2e2e33',PAPER='#f6f3ea';
    try{await Promise.all([document.fonts.load('120px "Gloria Hallelujah"'),document.fonts.load('40px "Patrick Hand"')])}catch(e){}
    const cover=await load('../img/'+G.slug+'.jpg');
    const S=1080,cv=document.createElement('canvas');cv.width=cv.height=S;const c=cv.getContext('2d');
    c.fillStyle=PAPER;c.fillRect(0,0,S,S);
    // faint pencil grain and a doodled frame
    c.fillStyle='rgba(46,46,51,.035)';for(let i=0;i<1400;i++){const x=(i*197)%S,y=(i*331+i*i)%S;c.fillRect(x,y,2,2)}
    c.strokeStyle=INK;c.lineWidth=5;c.lineJoin='round';c.beginPath();for(let i=0;i<=80;i++){const t=i/80,p=t*4,k=Math.floor(p),f=p-k,w=12*Math.sin(i*1.7);
      const pts=[[40,40],[S-40,40],[S-40,S-40],[40,S-40],[40,40]];const a=pts[k],b=pts[k+1]||pts[4];c.lineTo(a[0]+(b[0]-a[0])*f+(k%2?w:0),a[1]+(b[1]-a[1])*f+(k%2?0:w))}c.stroke();
    // site name, hand lettered
    c.textAlign='center';c.textBaseline='alphabetic';c.fillStyle=INK;c.font='62px '+F;c.fillText((G.site||'Sketchpad Arcade').toUpperCase(),S/2,120);
    // cover art in a pencil frame
    const cs=470,cx=(S-cs)/2,cy=162;
    c.save();rr(c,cx,cy,cs,cs,26);c.clip();if(cover)c.drawImage(cover,cx,cy,cs,cs);c.restore();
    c.lineWidth=6;c.strokeStyle=INK;rr(c,cx,cy,cs,cs,26);c.stroke();
    // "I scored" + the big number
    c.font='54px '+F2;c.fillStyle='#55555c';c.fillText(d.lead||'I scored',S/2,712);
    const big=nf(d.score);fitText(c,big,S-120,150,400,F);
    c.fillStyle=INK;c.fillText(big,S/2,852);
    c.lineWidth=4;c.strokeStyle='#c99a1a';c.beginPath();c.moveTo(S/2-c.measureText(big).width/2-10,872);c.quadraticCurveTo(S/2,886,S/2+c.measureText(big).width/2+10,870);c.stroke();
    const line=(d.line?d.line+' · ':'')+'in '+(G.name||'');
    fitText(c,line,S-140,46,400,F2);c.fillStyle=INK;c.fillText(line,S/2,930);
    // challenge + link, in a wobbly box
    const pill='Can you beat me? '+(G.short||'sketchpadarcade.com');fitText(c,pill,S-200,38,400,F2);
    const pw=c.measureText(pill).width+72,ph=72,px=(S-pw)/2,py=962;
    c.fillStyle='#f3e6b0';rr(c,px,py,pw,ph,30);c.fill();c.lineWidth=4;c.strokeStyle=INK;c.stroke();
    c.fillStyle=INK;c.fillText(pill,S/2,py+49);
    return new Promise(r=>cv.toBlob(b=>r(b),'image/png'));
  }
  function message(d){return (d.lead||'I scored')+' '+nf(d.score)+(d.line?' ('+d.line+')':'')+' in '+G.name+' on '+(G.site||'Sketchpad Arcade')+'! Can you beat me?'}
  async function open(d){
    try{if(window.va)window.va('event',{name:'Share score',data:{game:G.slug}})}catch(e){}
    if(!sheet){sheet=document.createElement('div');sheet.className='bda-sc';sheet.hidden=true;sheet.setAttribute('role','dialog');sheet.setAttribute('aria-modal','true');sheet.setAttribute('aria-label','Share your score');
      sheet.addEventListener('click',e=>{if(e.target===sheet)close()});document.addEventListener('keydown',e=>{if(e.key==='Escape'&&sheet&&!sheet.hidden)close()});document.body.appendChild(sheet)}
    sheet.innerHTML='<div class="in"><img alt="Your score card"><div class="row"><button type="button" class="go" data-a="share">Share</button><a class="alt" data-a="save" download>Save image</a><button type="button" class="alt" data-a="copy">Copy link</button></div><button type="button" class="x">Close</button></div>';
    sheet.hidden=false;
    const blob=await makeCard(d);const url=URL.createObjectURL(blob);
    const img=sheet.querySelector('img');img.src=url;img.alt='Score card: '+message(d);
    const file=new File([blob],(G.slug||'score')+'-score.png',{type:'image/png'});
    const save=sheet.querySelector('[data-a=save]');save.href=url;save.download=file.name;
    const text=message(d);
    sheet.querySelector('[data-a=share]').onclick=async()=>{
      try{if(navigator.canShare&&navigator.canShare({files:[file]})){await navigator.share({files:[file],title:G.name,text:text+' '+G.url});return}
        if(navigator.share){await navigator.share({title:G.name,text,url:G.url});return}}catch(e){if(e&&e.name==='AbortError')return}
      copyText(text+' '+G.url,'Message and link copied')};
    sheet.querySelector('[data-a=copy]').onclick=()=>copyText(G.url,'Link copied');
    sheet.querySelector('.x').onclick=close;
    sheet.querySelector('[data-a=share]').focus();
  }
  function close(){if(sheet)sheet.hidden=true}
  async function copyText(t,msg){let ok=false;try{await navigator.clipboard.writeText(t);ok=true}catch(e){const ta=document.createElement('textarea');ta.value=t;ta.style.position='fixed';ta.style.opacity='0';document.body.appendChild(ta);ta.select();try{ok=document.execCommand('copy')}catch(_){}ta.remove()}
    const b=sheet&&sheet.querySelector('[data-a=copy]');if(b){const o=b.textContent;b.textContent=ok?'Copied!':'Copy failed';setTimeout(()=>b.textContent=o,1500)}}
  function button(d){const b=document.createElement('button');b.type='button';b.className='bda-scorebtn';b.innerHTML=ICON+'<span>Share my score</span>';
    b.addEventListener('click',e=>{e.stopPropagation();open(d)});return b}
  window.BDA=window.BDA||{};
  window.BDA.shareScore=function(d){
    let host=d&&d.into;if(typeof host==='string')host=document.querySelector(host);
    if(host)host.querySelectorAll('.bda-scorebtn').forEach(x=>x.remove());
    if(!d||d.score==null||d.score===''||(typeof d.score==='number'&&!(d.score>0)))return;
    cur=d;
    if(host){const b=button(d);
      const after=d.after&&host.querySelector(d.after);if(after)after.insertAdjacentElement('afterend',b);else host.appendChild(b);return b}
    // no card given: a floating button that goes away on the next tap anywhere else
    if(floatBtn)floatBtn.remove();floatBtn=button(d);floatBtn.classList.add('float');document.body.appendChild(floatBtn);
    const fb=floatBtn;setTimeout(()=>document.addEventListener('pointerdown',function h(e){if(!fb.contains(e.target)&&!(sheet&&sheet.contains(e.target))){fb.remove();document.removeEventListener('pointerdown',h,true)}},true),400);
    return fb};
  window.BDA.hideScore=function(){if(floatBtn){floatBtn.remove();floatBtn=null}};
})();
</script>"""
FIT_TITLE_JS = """<script>
(()=>{const h=document.querySelector('.sa-head h1');if(!h)return;let base=0;
function fit(){h.style.fontSize='';base=parseFloat(getComputedStyle(h).fontSize);let fs=base;
  while(h.scrollWidth>h.clientWidth+1&&fs>14){fs-=1;h.style.fontSize=fs+'px'}}
fit();addEventListener('resize',fit);if(document.fonts&&document.fonts.ready)document.fonts.ready.then(fit);})();
</script>"""

def count_js(slug, on_load):
    """Counts a play: once per game per browser per day, so refreshes don't inflate the ranking.
    on_load=True counts when the play page opens; False counts clicks on [data-count] links
    (for games hosted on their own domain, like Gull Run: Evo)."""
    fn = ("(()=>{const s=%s;function count(){if(window.name==='bda-reel')return;try{if(localStorage.getItem('arc-nocount')==='1')return;const k='bda-played-'+s,d=new Date().toISOString().slice(0,10);"
          "if(localStorage.getItem(k)===d)return;localStorage.setItem(k,d)}catch(e){}"
          "try{fetch('/api/play?game='+encodeURIComponent(s),{method:'POST',keepalive:true}).catch(()=>{})}catch(e){}}" % json.dumps(slug))
    fn += "count();" if on_load else "document.querySelectorAll('[data-count]').forEach(a=>a.addEventListener('click',count));"
    return "<script>" + fn + "})();</script>"

def share_attrs(url, title, text):
    return f'data-share-url="{E(url)}" data-share-title="{E(title)}" data-share-text="{E(text)}"'

def site_share():
    return share_attrs(SITE.get('url', '').rstrip('/') + '/', SITE['name'], f'{SITE["name"]}: free hand-drawn pencil-and-paper games, right in your browser.')

def game_share(g):
    base = SITE.get("url", "").rstrip("/")
    return share_attrs(f'{base}/{g["slug"]}', g["name"], f'Play {g["name"]} free on {SITE["name"]}! {g["tagline"]}')

END_HOME_JS = '<script>\n/* Home button on every end screen: added next to the game\'s own "Play again" style button, once per card. */\n(()=>{const RX=/(^|\\s)again\\b|^(retry|replay|try again|start over|new game|next level|next beach|back to start|keep going|play on)\\b/i;\nconst ICON='+json.dumps(HOME_ICON)+';\nfunction vis(b){const r=b.getBoundingClientRect();if(r.width<2||r.height<2)return false;const c=getComputedStyle(b);return c.visibility!==\'hidden\'&&c.display!==\'none\'&&+c.opacity!==0}\nfunction scan(){document.querySelectorAll(\'.sa-endhome\').forEach(h=>{const p=h.previousElementSibling;if(!p||!p.dataset.saHome){h.remove()}});document.querySelectorAll(\'[data-sa-home]\').forEach(b=>{if(!b.nextElementSibling||!b.nextElementSibling.classList.contains(\'sa-endhome\'))delete b.dataset.saHome});document.querySelectorAll(\'button,a\').forEach(b=>{if(b.dataset.saHome||b.closest(\'.sa-head,.sa-endhome,nav,header\'))return;\n  const t=(b.textContent||\'\').replace(/\\s+/g,\' \').trim();if(!t||t.length>24||!RX.test(t)||/^restart/i.test(t))return;if(!vis(b))return;\n  const box=b.parentElement;if(!box||box.querySelector(\':scope>.sa-endhome\'))return;b.dataset.saHome=\'1\';\n  const a=document.createElement(\'a\');a.className=\'sa-endhome\';a.href=\'../\';a.innerHTML=ICON+\'<span>Home</span>\';a.setAttribute(\'aria-label\',\'Home: all games\');\n  const fx=getComputedStyle(box).display;if(/flex|grid/.test(fx)&&getComputedStyle(box).flexDirection!==\'column\'&&fx.indexOf(\'grid\')<0){a.style.margin=\'0 0 0 8px\'}\n  b.insertAdjacentElement(\'afterend\',a)})}\nlet t;new MutationObserver(()=>{clearTimeout(t);t=setTimeout(scan,150)}).observe(document.body,{subtree:true,childList:true,attributes:true,attributeFilter:[\'hidden\',\'class\',\'style\',\'open\']});\naddEventListener(\'load\',scan);setTimeout(scan,600)})();\n</script>'
BACK_CSS = '<style>.sa-endhome{display:inline-flex;align-items:center;justify-content:center;gap:6px;margin:8px auto 0;padding:7px 16px;font:400 1.1rem/1 "Patrick Hand","Comic Sans MS","Chalkboard SE",cursive;text-decoration:none;color:#2e2e33;background:#f6f3ea;border:2px solid #2e2e33;border-radius:15px 255px 15px 225px/225px 15px 255px 15px;box-shadow:2px 2px 0 #55555c;pointer-events:auto;position:relative;z-index:5}.sa-endhome svg{width:17px;height:17px}.sa-endhome:active{transform:translate(1px,2px)}.sa-homeic svg{width:19px;height:19px}.sa-head{position:relative;z-index:30}.sa-share{flex:none;display:inline-flex;align-items:center;justify-content:center;width:38px;height:38px;padding:0;border-radius:255px 15px 225px 15px/15px 225px 15px 255px;cursor:pointer;background:#f3e6b0;color:#2e2e33;border:2px solid #2e2e33;box-shadow:2px 2px 0 #55555c}.sa-share:active{transform:translate(2px,2px);box-shadow:none}.sa-share svg{width:18px;height:18px}.sa-share:focus-visible,.sa-back:focus-visible{outline:3px solid #2e2e33;outline-offset:2px}.sa-head{min-width:0}.sa-head h1{min-width:0;white-space:nowrap;overflow:hidden}.sa-back{flex:none;display:inline-flex;align-items:center;justify-content:center;width:36px;height:36px;border-radius:15px 255px 15px 225px/225px 15px 255px 15px;border:2px solid #2e2e33;background:#f6f3ea;color:#2e2e33;font:400 22px/1 "Patrick Hand","Comic Sans MS",cursive;text-decoration:none;box-shadow:2px 2px 0 #55555c}.sa-head{display:flex;align-items:center;gap:8px;min-width:0}</style>'

# Games that are portrait-shaped by nature (boards, grids, word games): on desktop they get a 4:3 stage with the
# content column capped, instead of the full 16:9 stage, so the HUD bars are not stretched across a tiny board.
MEDIUM_STAGE = {"guess-my-doodle", "sketch-with-friends", "sketchers", "connect-sketch", "blot-sweeper", "save-the-doodle",
    "doodle-doku", "crayon-code", "tic-tac-doodle", "doodle-sos", "box-doodles", "paper-boats", "marble-blitz", "even-sketch",
    "letter-scramble", "paper-plane-dash", "margin-merge", "note-quest", "letter-links", "bubble-doodle", "no-2-pencil",
    "scribble-blocks", "drop-swap", "pencil-path", "space-blaster", "space-glass", "word-scribble", "paper-gates"}

# Per-game extras inside the desktop media query, for layouts that size themselves from the width.
DESKTOP_EXTRA = {
    "drop-swap": "body>.app .boardwrap{width:min(100%,calc(100dvh - 290px))!important;margin:0 auto}",
}

def desktop_css(g):
    """Desktop only (mouse + wide window): the game fills a stage in the middle of the screen, full height, with the sides
    showing the game's own cover art softly blurred. Three stage shapes, picked per game ("stage" in games.json overrides):
    wide (16:9, the content fills it), medium (4:3, content column capped at 720px) and tall (the old 9:16 phone shape).
    Phones and tablets never match this media query, so mobile is untouched."""
    img = f'../img/{g["slug"]}.jpg'
    stage = g.get("stage") or ("medium" if g["slug"] in MEDIUM_STAGE else "wide")
    ratio = {"tall": "9/16", "medium": "4/3", "wide": "16/9"}[stage]
    width = f"min(100vw,calc(100vh*{ratio}));width:min(100vw,calc(100dvh*{ratio}))"
    col = {"tall": "max-width:none!important", "medium": "max-width:720px!important;width:100%", "wide": "max-width:none!important;width:100%"}[stage]
    return ("<style>@media (hover:hover) and (pointer:fine) and (min-aspect-ratio:3/4) and (min-width:700px){"
        "html{background:#e9e5d8!important;height:100%;overflow:hidden}"
        f"html::before{{content:'';position:fixed;inset:-60px;z-index:-1;background:#e9e5d8 url({img}) center/cover no-repeat;filter:blur(30px) opacity(.5)}}"
        f"body{{width:{width};height:100vh;height:100dvh;margin:0 auto!important;position:relative;overflow:hidden;"
        "transform:translateZ(0);box-shadow:0 0 0 2px #2e2e33,8px 8px 0 #55555c}"
        f"body>.app,body>.wrap,body>#app{{{col}}}"
        + DESKTOP_EXTRA.get(g["slug"], "")
        + "}</style>")

def online_js():
    """Invite-a-friend settings (Supabase project URL and public key) from games.json "online". Empty when not set up."""
    o = SITE.get("online") or {}
    if not (o.get("url") and o.get("key")): return ""
    return "<script>window.SA_ONLINE=" + json.dumps({"url": o["url"], "key": o["key"]}) + ";</script>"

ONLINE_GAMES = {g["slug"] for g in GAMES if g.get("online")}

def play_page(g):
    s = (ROOT / "src" / "games" / f'{g["slug"]}.html').read_text()
    s = s.replace("</head>", (online_js() if g["slug"] in ONLINE_GAMES else "") + PAPER_STYLE + "\n" + BACK_CSS + "\n" + SHARE_CSS + "\n" + desktop_css(g) + "\n" + ANALYTICS + "</head>", 1)
    s = re.sub(r"<h1([^>]*)>(.*?)</h1>", lambda m: f'<div class="sa-head"><a class="sa-back sa-homeic" href="../" aria-label="Home: all {E(SITE["name"])} games" title="Home">{HOME_ICON}</a><h1{m.group(1)}>{m.group(2)}</h1><a class="sa-back sa-guide" href="/{g["slug"]}" aria-label="{E(g["name"])} game guide" title="Game guide">?</a><button class="sa-share" type="button" aria-label="Share {E(g["name"])}" {game_share(g)}>{SHARE_ICON}</button></div>', s, count=1)
    base = SITE.get("url", "https://www.sketchpadarcade.com").rstrip("/")
    host = re.sub(r"^https?://(www\.)?", "", base)
    game = json.dumps({"slug": g["slug"], "name": g["name"], "site": SITE["name"], "url": f'{base}/{g["slug"]}', "short": f'{host}/{g["slug"]}'})
    s = s.replace("</body>", END_HOME_JS + "\n" + f"<script>window.BDA_GAME={game};</script>\n" + count_js(g["slug"], True) + "\n" + SHARE_JS + "\n" + SCORE_SHARE + "\n" + FIT_TITLE_JS + "\n</body>", 1)
    s = s.replace("<title>", f'<meta name="robots" content="noindex">\n<title>', 1)
    nb = book_with_page(g) or BOOK
    cfg = {"page": "play", "slug": g["slug"], "name": g["name"], "portrait": bool(g.get("portrait")),
           "next": [{"slug": o["slug"], "name": o["name"]} for o in related(g, 3)],
           "book": {"slug": nb["slug"], "title": nb["title"]} if nb else None}
    s = s.replace("</head>", ARC_CSS + "\n" + arc_tag(cfg) + "</head>", 1)
    return clean_links(s)

def reel_page():
    """Reel Studio (/reel): frames a live game on a sketchbook page for phone screen recordings. Unlisted and noindex.
    Hooks live in src/reel-hooks.json and post text in src/reel-copy.json; games without their own get the generic ones."""
    hooks = json.loads((ROOT / "src" / "reel-hooks.json").read_text())
    hooks = {k: v for k, v in hooks.items() if k != "_note"}
    games = [{"slug": g["slug"], "name": g["name"], "tagline": g["tagline"], "genre": g["genre"]} for g in GAMES if not g.get("play_url")]
    copy = json.loads((ROOT / "src" / "reel-copy.json").read_text())
    copy.pop("_note", None)
    data = json.dumps({"games": games, "hooks": hooks, "copy": copy}, ensure_ascii=False).replace("</", "<\\/")
    s = (ROOT / "src" / "reel.html").read_text()
    return s.replace("/*REEL_DATA*/null", data, 1)

REEL_MANIFEST = {"name": "Sketchpad Arcade Reel Studio", "short_name": "Reel Studio", "start_url": "/reel", "scope": "/",
    "display": "standalone", "background_color": "#f6f3ea", "theme_color": "#f6f3ea",
    "icons": [{"src": "/brand/icon-192.png", "sizes": "192x192", "type": "image/png"}, {"src": "/brand/icon-512.png", "sizes": "512x512", "type": "image/png"}]}

def stats_page():
    """Game Stats (/stats): play counts per game from /api/stats. Unlisted and noindex."""
    games = [{"slug": g["slug"], "name": g["name"], "genre": g.get("genre", ""), "added": g.get("added", "")} for g in GAMES]
    data = json.dumps(games, ensure_ascii=False).replace("</", "<\\/")
    return (ROOT / "src" / "stats.html").read_text().replace("/*STATS_GAMES*/null", data, 1)

def thumbs():
    """Small WebP copies of the square covers for game cards (400px, a fraction of the 640px JPG), kept in src/img/t/
    so they only get redrawn when a cover changes. Needs Pillow; without it the cards fall back to copies of the JPGs."""
    t = ROOT / "src" / "img" / "t"; t.mkdir(exist_ok=True)
    srcs = [(g["slug"], ROOT / "src" / "img" / f'{g["slug"]}.jpg') for g in GAMES] + [(f'book-{b["slug"]}', ROOT / "src" / b["dir"] / "thumb.jpg") for b in BOOKS]
    for name, src in srcs:
        dst = t / f"{name}.webp"
        if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
            try:
                from PIL import Image
                im = Image.open(src).convert("RGB"); im.thumbnail((400, 400), Image.LANCZOS); im.save(dst, "WEBP", quality=80, method=6)
            except ImportError:
                shutil.copy(src, dst)
    shutil.copytree(t, OUT / "img" / "t", dirs_exist_ok=True)

def social_data():
    """One record per game for social posts (Facebook, Pinterest, YouTube), all from games.json. Published at /social.json
    and shown on /share-kit, so a post never has to be written from scratch. Nothing is posted anywhere automatically."""
    base = SITE["url"].rstrip("/")
    tags = {"Arcade": "#arcadegames", "Puzzle": "#puzzlegames", "Word": "#wordgames", "Versus": "#twoplayergames"}
    out = []
    for g in GAMES:
        url = f'{base}/{g["slug"]}'
        hashtags = ["#" + re.sub(r"[^A-Za-z0-9]", "", SITE["name"]), "#" + re.sub(r"[^A-Za-z0-9]", "", g["name"].title()), tags.get(g["genre"], "#freegames"), "#browsergames", "#familygames"]
        out.append({"slug": g["slug"], "name": g["name"], "genre": g["genre"], "url": url, "image": f'{base}/img/{g["slug"]}.jpg',
            "tagline": g["tagline"], "description": g["meta"], "hashtags": hashtags,
            "facebook": f'{g["tagline"]} Play {g["name"]} free on {SITE["name"]}, no downloads or sign-ups: {url}',
            "pinterest": {"title": f'{g["name"]}: free {g["genre"].lower()} game', "description": f'{g["tagline"]} Free to play in your browser on {SITE["name"]}. ' + " ".join(hashtags[:4]), "link": url, "image": f'{base}/img/{g["slug"]}.jpg'},
            "youtube": {"title": f'{g["name"]} | free {g["genre"].lower()} game on {SITE["name"]}',
                        "description": f'{g["tagline"]}\n\nPlay {g["name"]} free: {url}\nMore games: {base}/\n\n{g["lead"]}\n\n' + " ".join(hashtags)}})
    return out

def share_kit():
    """/share-kit (unlisted, noindex): every game's post text ready to copy, built from social_data()."""
    rows = "".join(f'''<section class="panel kit" id="{E(x["slug"])}"><img src="img/t/{E(x["slug"])}.webp" alt="" width="96" height="96" loading="lazy">
<div><h2>{E(x["name"])}</h2><p class="u">{E(x["url"])}</p><div class="btnrow">
<button class="btn small share" type="button" data-copy="{E(x["facebook"])}">Facebook post</button>
<button class="btn small share" type="button" data-copy="{E(x["pinterest"]["title"] + chr(10) + x["pinterest"]["description"] + chr(10) + x["url"])}">Pinterest pin</button>
<button class="btn small share" type="button" data-copy="{E(x["youtube"]["title"] + chr(10) + chr(10) + x["youtube"]["description"])}">YouTube text</button>
<a class="btn small share" href="img/{E(x["slug"])}.jpg" download>Cover image</a></div></div></section>''' for x in social_data())
    body = f'''<div class="wrap prose" style="max-width:900px"><h1>Share kit</h1>
<p>Post text for every game, made from the game pages. Tap a button to copy it, then paste it into Facebook, Pinterest or YouTube. The same data is at <a href="social.json">/social.json</a>. Nothing here posts anything for you.</p>
{rows}</div>
<style>.kit{{display:grid;grid-template-columns:96px minmax(0,1fr);gap:16px;align-items:start;margin:0 0 16px}}.kit img{{border:2px solid var(--ink);border-radius:10px}}.kit h2{{margin:0 0 2px}}.kit .u{{margin:0 0 10px;color:var(--muted);font-size:.95rem;overflow-wrap:anywhere}}.kit .btnrow{{gap:8px}}</style>
<script>document.addEventListener('click',async e=>{{const b=e.target.closest('[data-copy]');if(!b)return;let ok=false;try{{await navigator.clipboard.writeText(b.dataset.copy);ok=true}}catch(x){{}}const t=b.textContent;b.textContent=ok?'Copied!':'Copy failed';setTimeout(()=>b.textContent=t,1400)}});</script>'''
    return page(f'Share kit | {SITE["name"]}', "Post text for every game.", body, extra_head='<meta name="robots" content="noindex">\n')

def build():
    if OUT.exists(): shutil.rmtree(OUT)
    (OUT / "play").mkdir(parents=True); (OUT / "img").mkdir()
    shutil.copytree(ROOT / "src" / "brand", OUT / "brand")
    if (ROOT / "src" / "assets").exists():  # per-game art, served at /assets/<slug>/...
        shutil.copytree(ROOT / "src" / "assets", OUT / "assets")
    shutil.copy(ROOT / "src" / "brand" / "icon-32.png", OUT / "favicon.png")
    (OUT / "index.html").write_text(home())
    (OUT / "about.html").write_text(about())
    for k, x in GENRE_PAGES.items():
        if any(g["genre"] == k for g in GAMES): (OUT / f'{x["slug"]}.html').write_text(genre_page(k))
    (OUT / "privacy.html").write_text(privacy())
    (OUT / "contact.html").write_text(contact())
    (OUT / "terms.html").write_text(terms())
    (OUT / "news.html").write_text(news())
    for b in BOOKS:
        shutil.copytree(ROOT / "src" / b["dir"], OUT / b["dir"])
        (OUT / f'{b["slug"]}.html').write_text(book_page(b))
    (OUT / "404.html").write_text(not_found())
    (OUT / "news").mkdir()
    for x in POSTS:
        (OUT / "news" / f'{x["slug"]}.html').write_text(post(x))
    (OUT / "reel.html").write_text(reel_page())
    (OUT / "stats.html").write_text(stats_page())
    (OUT / "reel.webmanifest").write_text(json.dumps(REEL_MANIFEST, indent=2) + "\n")
    (OUT / "arcade.js").write_text(ARC_SRC)
    thumbs()
    (OUT / "share-kit.html").write_text(share_kit())
    (OUT / "social.json").write_text(json.dumps(social_data(), indent=1, ensure_ascii=False) + "\n")
    for g in GAMES:
        (OUT / f'{g["slug"]}.html').write_text(detail(g))
        if not g.get("play_url"):  # games hosted on their own domain link out instead
            (OUT / "play" / f'{g["slug"]}.html').write_text(play_page(g))
        shutil.copy(ROOT / "src" / "img" / f'{g["slug"]}.jpg', OUT / "img" / f'{g["slug"]}.jpg')
    (OUT / "ads.txt").write_text(f"google.com, {ADSENSE_CLIENT.replace('ca-', '')}, DIRECT, f08c47fec0942fa0\n")
    (OUT / "vercel.json").write_text(json.dumps({"cleanUrls": True}, indent=2) + "\n")
    url = SITE.get("url", "").rstrip("/")
    if url:
        pages = ["", *[x["slug"] for k, x in GENRE_PAGES.items() if any(g["genre"] == k for g in GAMES)], *[b["slug"] for b in BOOKS], "about", "news", "contact", "privacy", "terms"] + [g["slug"] for g in GAMES] + [f'news/{x["slug"]}' for x in POSTS]
        img = {g["slug"]: f'{url}/img/{g["slug"]}.jpg' for g in GAMES} | {b["slug"]: f'{url}/{b["dir"]}/cover.jpg' for b in BOOKS}
        (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n' +
            "".join(f"  <url><loc>{url}/{p}</loc>" + (f"<image:image><image:loc>{img[p]}</image:loc></image:image>" if p in img else "") + "</url>\n" for p in pages) + "</urlset>\n")
        (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {url}/sitemap.xml\n")
    else:
        (OUT / "robots.txt").write_text("User-agent: *\nAllow: /\n")
    # the play counter only accepts games that are on the site
    (ROOT / "api" / "_slugs.js").write_text("// Written by build.py. Games the play counter accepts, and the other pages the event counter accepts.\nexport const SLUGS = " + json.dumps([g["slug"] for g in GAMES]) + ";\n"
        + "export const PAGES = " + json.dumps(["_site", "home", "other", *[b["slug"] for b in BOOKS]]) + ";\n")
    print("built", len(GAMES), "games into", OUT)

if __name__ == "__main__":
    build()
