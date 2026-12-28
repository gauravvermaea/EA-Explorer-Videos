"""Writes index.html: every video in videos/ in tabs, played from the files next to it.

Download the repository (Code > Download ZIP, or git clone), open index.html in a browser and watch: nothing comes from
the internet, so it works on a machine that cannot reach YouTube, on an intranet or from a document management system.

Run it again after adding videos:   python make-page.py
"""
from __future__ import annotations

import html
import re
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
VIDEOS = HERE / "videos"

TABS = [  # (tab, folder under videos/ or "" for the top level, what it is)
    ("Start here", "", "The Story, the two-minute film, then the 30-minute demo."),
    ("Demos", "Demos", "The demos: EA Explorer told as stories at Protea Insurance, from the short product demo to each role."),
    ("Guides", "Guides", "The guides: each walks through one of the printed guides."),
    ("EA Explorer at work", "EA-Explorere-At-Work", "Short stories of people at work in EA Explorer, one for each role."),
    ("How do I", "how-do-i", "Short videos, one task each."),
    ("Labs", "Labs", "The Lab: EA Explorer in your browser, in a GitHub codespace, with nothing to install."),
]
# The 30-minute demo in Start here, after The Story and the two-minute film (owner, 28 Dec 2026, 17:38: "The 30 min demo
# is uploaded to here - https://youtu.be/N18JiQhTgUY"; 18:35: "The demo was supposed to be after northwind"): its file
# stays in Demos/ and is listed there too.
FEATURED = ("Demos/20-01-product-demo-30-minutes", "EA Explorer: the 30-minute demo")
DEMO_ON_YOUTUBE = "https://youtu.be/N18JiQhTgUY"


def title_of(name: str) -> str:
    """'0003 - Install guide' -> 'Install guide'; '02-a-day-at-protea-insurance' -> 'A day at protea insurance'."""
    t = re.sub(r"^[\d\s_\-]+(?=[A-Za-z])", "", Path(name).stem)
    t = t.replace("_s_", "'s_").replace("___", " & ")
    t = re.sub(r"[_]+", " ", t).replace("-", " ") if " " not in t or "_" in t else t
    t = re.sub(r"\s+", " ", t).strip()
    return (t[:1].upper() + t[1:]) if t else name


def items(folder: str) -> list[dict]:
    base = VIDEOS / folder if folder else VIDEOS
    out = []
    if not base.is_dir():
        return out
    for f in sorted(base.glob("*.mp4"), key=lambda p: p.name.lower()):
        srt, txt = f.with_suffix(".srt"), f.with_suffix(".txt")
        out.append({"title": title_of(f.name), "mp4": f, "srt": srt if srt.exists() else None, "txt": txt if txt.exists() else None})
    if folder:
        for d in sorted((p for p in base.iterdir() if p.is_dir()), key=lambda p: p.name.lower()):
            whole = d / (d.name + ".mp4")
            srt, txt = d / (d.name + ".srt"), d / (d.name + ".txt")
            subs = {"srt": srt if srt.exists() else None, "txt": txt if txt.exists() else None}
            parts = parts_of(d)
            if parts:  # a long video cut into parts for GitHub: one entry each, played one after the other
                for i, part in enumerate(parts, 1):
                    out.append({"title": f"{title_of(d.name)} (part {i} of {len(parts)})", "mp4": part,
                                "next": parts[i] if i < len(parts) else None, **(subs if i == 1 else {"srt": None, "txt": None})})
                continue
            mp4 = whole if whole.exists() else next(iter(sorted(d.glob("*.mp4"))), None)
            if mp4:
                if mp4 != whole:
                    srt, txt = d / (mp4.stem + ".srt"), d / (mp4.stem + ".txt")
                    subs = {"srt": srt if srt.exists() else None, "txt": txt if txt.exists() else None}
                out.append({"title": title_of(d.name), "mp4": mp4, **subs})
    return out


def parts_of(d: Path) -> list[Path]:
    """<name>-part1.mp4, <name>-part2.mp4, ... in order (part 10 after part 9); none unless there are two or more."""
    found = [(int(m.group(1)), f) for f in d.glob(f"{d.name}-part*.mp4")
             if (m := re.fullmatch(re.escape(d.name) + r"-part(\d+)\.mp4", f.name))]
    return [f for _, f in sorted(found)] if len(found) >= 2 else []


def href(p: Path) -> str:
    return quote(p.relative_to(HERE).as_posix())


def card(v: dict) -> str:
    extra = "".join(f' · <a href="{href(v[k])}" download>{label}</a>' for k, label in (("srt", "subtitles"), ("txt", "transcript")) if v[k])
    nxt = f' data-next="{href(v["next"])}"' if v.get("next") else ""
    return (f'<li data-title="{html.escape(v["title"].lower())}"><button type="button" data-src="{href(v["mp4"])}"{nxt}>'
            f'▶ {html.escape(v["title"])}</button><span class="links"><a href="{href(v["mp4"])}" download>download</a>{extra}</span></li>')


def featured() -> list[dict]:
    """The 30-minute demo, when its file is here, for the top of Start here."""
    d = VIDEOS / FEATURED[0]
    mp4 = d / (d.name + ".mp4")
    if not mp4.is_file():
        return []
    srt, txt = d / (d.name + ".srt"), d / (d.name + ".txt")
    return [{"title": FEATURED[1], "mp4": mp4, "srt": srt if srt.exists() else None, "txt": txt if txt.exists() else None}]


def page() -> str:
    tabs, panels = [], []
    for name, folder, words in TABS:
        vs = items(folder) + (featured() if not folder else [])
        if not vs:
            continue
        tid = re.sub(r"[^a-z]+", "-", name.lower()).strip("-")
        sel = ' aria-selected="true"' if not tabs else ""
        tabs.append(f'<button type="button" role="tab" data-tab="{tid}"{sel}>'
                    f'{html.escape(name)} <span class="n">{len(vs)}</span></button>')
        panels.append(f'<section id="{tid}" role="tabpanel"{"" if len(panels) == 0 else " hidden"}><p class="quiet">{html.escape(words)}</p>'
                      f'<ul class="list">{"".join(card(v) for v in vs)}</ul></section>')
    return (PAGE.replace("{{tabs}}", "".join(tabs)).replace("{{panels}}", "".join(panels))
            .replace("{{demo}}", DEMO_ON_YOUTUBE).replace("{{demo_words}}", DEMO_ON_YOUTUBE[8:]))


PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>EA Explorer videos</title>
<style>
:root{--fg:#1d2433;--muted:#5b6478;--line:#d9dee8;--bg:#f6f7fa;--card:#fff;--accent:#1f5fbf}
*{box-sizing:border-box}body{margin:0;font:15px/1.5 system-ui,Segoe UI,Arial,sans-serif;color:var(--fg);background:var(--bg)}
header{background:var(--card);border-bottom:1px solid var(--line);padding:16px 24px}h1{margin:0;font-size:22px}
header p{margin:4px 0 0;color:var(--muted)}main{display:grid;grid-template-columns:minmax(0,1fr) 380px;gap:20px;padding:20px 24px;max-width:1400px;margin:auto}
.player{background:#000;border-radius:8px;overflow:hidden;position:sticky;top:12px}video{width:100%;display:block;max-height:70vh;background:#000}
.now{background:var(--card);padding:10px 14px;border:1px solid var(--line);border-top:0;border-radius:0 0 8px 8px}.now h2{margin:0;font-size:17px}
.side{background:var(--card);border:1px solid var(--line);border-radius:8px;display:flex;flex-direction:column;max-height:calc(100vh - 140px)}
[role=tablist]{display:flex;flex-wrap:wrap;gap:4px;padding:8px;border-bottom:1px solid var(--line)}
[role=tab]{border:1px solid var(--line);background:var(--bg);border-radius:6px;padding:6px 10px;cursor:pointer;font:inherit}
[role=tab][aria-selected=true]{background:var(--accent);color:#fff;border-color:var(--accent)}.n{opacity:.7;font-size:12px}
input[type=search]{margin:8px;padding:7px 10px;border:1px solid var(--line);border-radius:6px;font:inherit}
.panels{overflow:auto;padding:0 8px 8px}.quiet{color:var(--muted);font-size:13px;margin:4px 4px 8px}
.list{list-style:none;margin:0;padding:0}.list li{border-bottom:1px solid var(--line);padding:6px 4px}
.list button{all:unset;cursor:pointer;display:block;color:var(--fg)}.list button:hover,.list li.on button{color:var(--accent);font-weight:600}
.links{font-size:12px;color:var(--muted)}.links a{color:var(--muted)}footer{color:var(--muted);font-size:13px;padding:0 24px 24px;max-width:1400px;margin:auto}
@media(max-width:900px){main{grid-template-columns:1fr}.player{position:static}.side{max-height:none}}
</style></head><body>
<header><h1>EA Explorer videos</h1><p>Every video, played from these files: nothing is fetched from the internet.
Also on YouTube: youtube.com/@ea-explorer-os. New here? Watch <strong>the 30-minute demo</strong>
(in Start here; on YouTube: <a href="{{demo}}" target="_blank" rel="noopener">{{demo_words}}</a>).</p></header>
<main>
<div><div class="player"><video id="v" controls preload="auto" playsinline></video></div>
<div class="now"><h2 id="t">Choose a video</h2></div></div>
<aside class="side"><div role="tablist">{{tabs}}</div>
<input type="search" id="q" placeholder="Find a video" aria-label="Find a video">
<div class="panels">{{panels}}</div></aside>
</main>
<footer>EA Explorer videos, CC BY 4.0 (see LICENSE). EA Explorer: github.com/gauravvermaea/EA-Explorer.
If a video does not play here, use its download link and open it in your video player.</footer>
<script>
const v=document.getElementById("v"),t=document.getElementById("t"),q=document.getElementById("q");
function play(b){document.querySelectorAll(".list li.on").forEach(x=>x.classList.remove("on"));b.parentElement.classList.add("on");
 v.src=b.dataset.src;t.textContent=b.textContent.replace(/^\\u25b6\\s*/,"");v.play().catch(()=>{});}
document.querySelectorAll(".list button").forEach(b=>b.addEventListener("click",()=>play(b)));
document.querySelectorAll("[role=tab]").forEach(tab=>tab.addEventListener("click",()=>{
 document.querySelectorAll("[role=tab]").forEach(x=>x.removeAttribute("aria-selected"));tab.setAttribute("aria-selected","true");
 document.querySelectorAll("[role=tabpanel]").forEach(p=>p.hidden=p.id!==tab.dataset.tab);q.value="";filter();}));
function filter(){const s=q.value.trim().toLowerCase();document.querySelectorAll("[role=tabpanel]:not([hidden]) li").forEach(li=>li.hidden=!!s&&!li.dataset.title.includes(s));}
q.addEventListener("input",filter);
v.addEventListener("ended",()=>{const b=document.querySelector(".list li.on button");const n=b&&b.dataset.next&&document.querySelector('.list button[data-src="'+b.dataset.next+'"]');if(n)play(n);});
const first=document.querySelector("[role=tabpanel]:not([hidden]) .list button");if(first){v.src=first.dataset.src+"#t=0.5";t.textContent=first.textContent.replace(/^\\u25b6\\s*/,"");first.parentElement.classList.add("on");}
</script></body></html>
"""

if __name__ == "__main__":
    (HERE / "index.html").write_text(page(), encoding="utf-8")
    print("Wrote index.html: open it in a browser.")
