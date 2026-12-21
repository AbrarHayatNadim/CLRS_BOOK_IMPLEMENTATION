"""Build tool for one algorithm folder.

    python engine/make.py check  algorithms/ch02_insertion_sort   # tests (Python + Java), trace, meta
    python engine/make.py stills algorithms/ch02_insertion_sort   # animation.html + still PNGs (fast preview)
    python engine/make.py video  algorithms/ch02_insertion_sort   # MP4 (slow: about 1 s of rendering per 1 s of video)
    python engine/make.py slides algorithms/ch02_insertion_sort   # docs/slides.html + docs/slides.pdf
    python engine/make.py page   algorithms/ch02_insertion_sort --site ../abrarhayatnadim.github.io
    python engine/make.py all    algorithms/ch02_insertion_sort --site ...

Folder convention (see engine/HELPER_GUIDE.md):
    meta.json, python/<slug>.py, python/test_<slug>.py, java/<Class>.java, java/<Class>Test.java,
    data/*, video/trace.py  ->  video/trace.json, video/animation.html, video/<slug>.mp4, docs/img/still_*.png
"""
from __future__ import annotations

import argparse
import asyncio
import base64
import html
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ENGINE = Path(__file__).resolve().parent
REPO = ENGINE.parent
REQUIRED = ["id", "slug", "name", "chapter", "section", "paradigm", "java_class", "problem_title", "problem",
            "problem_points", "idea", "complexity", "uses", "takeaways", "result", "python_snippet", "java_snippet",
            "run_python", "run_java", "interview"]
CHROME = "/usr/bin/google-chrome"


def meta_of(folder: Path) -> dict:
    m = json.loads((folder / "meta.json").read_text())
    missing = [k for k in REQUIRED if k not in m]
    if missing:
        raise SystemExit(f"meta.json missing: {missing}")
    m["folder"] = f"algorithms/{folder.name}"
    return m


def sh(cmd, cwd=None, check=True):
    r = subprocess.run(cmd, cwd=cwd, shell=True, capture_output=True, text=True)
    out = "\n".join(l for l in (r.stdout + r.stderr).splitlines() if "JAVA_TOOL_OPTIONS" not in l and "_JAVA_OPTIONS" not in l)
    if check and r.returncode != 0:
        raise SystemExit(f"FAILED: {cmd}\n{out}")
    return out


# ------------------------------------------------------------------- check
def check(folder: Path):
    m = meta_of(folder)
    slug, cls = m["slug"], m["java_class"]
    print(sh(f"{sys.executable} -m unittest -q test_{slug}", cwd=folder / "python").strip().splitlines()[-1])
    build = Path("/tmp/jbuild") / folder.name
    shutil.rmtree(build, ignore_errors=True); build.mkdir(parents=True)
    sh(f"javac -d {build} *.java", cwd=folder / "java")
    out = sh(f"java -cp {build} {cls}Test", cwd=folder / "java")
    print("java:", out.strip().splitlines()[-1] if out.strip() else "(no output)")
    sh(f"java -cp {build} {cls}", cwd=folder / "java")
    sh(f"{sys.executable} trace.py", cwd=folder / "video")
    t = json.loads((folder / "video" / "trace.json").read_text())
    total = sum(s["dur"] for s in t["steps"])
    print(f"trace: {len(t['steps'])} steps, {total:.0f}s; stills: {sum(s['still'] for s in t['steps'])}")
    if total > 110:
        print("WARNING: animation longer than 110 s; shorten (fewer steps or smaller input).")
    return m


# ---------------------------------------------------------------- player
def build_player(folder: Path, m: dict) -> Path:
    t = json.loads((folder / "video" / "trace.json").read_text())
    t["meta"] = {k: m[k] for k in m if k in ("name", "section", "paradigm", "problem", "complexity", "uses", "result",
                                              "run_python", "run_java", "folder")}
    src = (ENGINE / "player.html").read_text()
    out = src.replace("/*TRACE*/null", json.dumps(t, ensure_ascii=False).replace("</", "<\\/")).replace("__TITLE__", html.escape(m["name"]))
    p = folder / "video" / "animation.html"
    p.write_text(out)
    return p


def _crop_all(outdir: Path):
    """still_k.png -> still_k_c.png: just the drawing (no header or caption), for slides."""
    from PIL import Image, ImageChops
    for f in sorted(outdir.glob("still_*.png")):
        if f.stem.endswith("_c"):
            continue
        im = Image.open(f).convert("RGB").crop((0, 66, 1280, 576))
        bg = Image.new("RGB", im.size, (247, 249, 252))
        box = ImageChops.difference(im, bg).convert("L").point(lambda v: 255 if v > 14 else 0).getbbox()
        if box:
            pad = 28
            box = (max(0, box[0] - pad), max(0, box[1] - pad), min(im.width, box[2] + pad), min(im.height, box[3] + pad))
            im = im.crop(box)
        im.save(f.with_name(f.stem + "_c.png"))


async def _stills(player: Path, outdir: Path):
    from playwright.async_api import async_playwright
    outdir.mkdir(parents=True, exist_ok=True)
    for old in list(outdir.glob("still_*.png")):
        old.unlink()
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME)
        pg = await b.new_page(viewport={"width": 1280, "height": 720})
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(player.as_uri() + "?capture")
        await pg.wait_for_timeout(400)
        times = await pg.evaluate("stillTimes()")
        for k, t in enumerate(times):
            await pg.evaluate(f"render({t})")
            await pg.screenshot(path=str(outdir / f"still_{k + 1}.png"), clip={"x": 0, "y": 0, "width": 1280, "height": 720})
        _crop_all(outdir)
        await pg.evaluate("render(2)")
        await pg.screenshot(path=str(outdir / "title.png"), clip={"x": 0, "y": 0, "width": 1280, "height": 720})
        await b.close()
        if errs:
            raise SystemExit(f"player errors: {errs}")
        return len(times)


def stills(folder: Path):
    m = meta_of(folder)
    player = build_player(folder, m)
    n = asyncio.run(_stills(player, folder / "docs" / "img"))
    print(f"stills: {n} written to {folder / 'docs' / 'img'}")


async def _film(player: Path, out: Path, fps=30):
    from playwright.async_api import async_playwright
    tmp = out.with_suffix(".tmp.mp4")
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME)
        pg = await b.new_page(viewport={"width": 1280, "height": 720})
        await pg.goto(player.as_uri() + "?capture")
        await pg.wait_for_timeout(400)
        total = await pg.evaluate("TOTAL")
        cdp = await pg.context.new_cdp_session(pg)
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(fps), "-c:v", "mjpeg",
                               "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p",
                               "-movflags", "+faststart", str(tmp)], stdin=subprocess.PIPE)
        for f in range(int(total * fps)):
            await pg.evaluate(f"render({f / fps})")
            r = await cdp.send("Page.captureScreenshot", {"format": "jpeg", "quality": 90,
                                                          "clip": {"x": 0, "y": 0, "width": 1280, "height": 720, "scale": 1}})
            ff.stdin.write(base64.b64decode(r["data"]))
        ff.stdin.close()
        rc = ff.wait()
        await b.close()
    if rc != 0:
        raise SystemExit("ffmpeg failed")
    os.replace(tmp, out)
    return total


def video(folder: Path):
    m = meta_of(folder)
    player = build_player(folder, m)
    out = folder / "video" / f"{m['slug']}.mp4"
    total = asyncio.run(_film(player, out))
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(min(10, total / 3)), "-i", str(out), "-frames:v", "1",
                    "-q:v", "4", str(folder / "docs" / "img" / "poster.jpg")], check=True)
    print(f"video: {out} ({total:.0f}s)")


# ----------------------------------------------------------------- slides
def esc(s):
    return html.escape(str(s))


def code_html(s):
    return esc(s)


def build_slides(folder: Path, m: dict) -> Path:
    tpl = (ENGINE / "slides_template.html").read_text()
    t = json.loads((folder / "video" / "trace.json").read_text())
    st = [s for s in t["steps"] if s["still"]]
    img = lambda k: f"img/still_{k}_c.png"
    pts = m["problem_points"]
    colors = ["#1f5f8b", "#f47230", "#2f6b4f"]
    cards = "".join(f'<div class="card" style="border-top-color:{colors[i % 3]}"><h3>{esc(p[0])}</h3><p>{p[1]}</p></div>' for i, p in enumerate(pts[:3]))
    flow = '<div class="ar">&rarr;</div>'.join(
        f'<div class="st{" now" if i == len(m["idea"]) - 1 else ""}"><b>{esc(a)}</b><span>{b.replace("<b>", "<strong>").replace("</b>", "</strong>")}</span></div>' for i, (a, b) in enumerate(m["idea"][:4]))
    walk = ""
    for k, s in enumerate(st[1:3], start=2):
        walk += f'<div class="col"><figure><img src="{img(k)}" alt="Step {k}"><figcaption>Figure {k}. {s["caption"]}</figcaption></figure></div>'
    if not walk:
        walk = f'<div class="col"><figure><img src="{img(1)}" alt="Step"><figcaption>{st[0]["caption"]}</figcaption></figure></div>'
    rows = "".join(f"<tr><td>{esc(k)}</td><td class='new'>{esc(v)}</td></tr>" for k, v in m["complexity"].items() if k != "notes")
    take = "".join(f'<div class="card" style="border-top-color:{colors[i % 3]}"><h3>{esc(a)}</h3><p>{b}</p></div>' for i, (a, b) in enumerate(m["takeaways"][:3]))
    sections = f'''
<section class="slide title on" data-sec="15" data-notes="{esc(m.get('notes_title', m['name'] + ', from section ' + m['section'] + ' of CLRS, applied to a real problem: ' + m['problem_title'] + '.'))}">
  <div class="kick">CLRS 4th ed. &middot; Section {esc(m['section'])} &middot; {esc(m['paradigm'])}</div>
  <h1>{esc(m['name'])}: {esc(m['problem_title'])}</h1>
  <div class="sub">{m.get('hook', '')}</div>
  <p class="who">Abrar Hayat Nadim &middot; Python and Java implementations with tests and an animated video</p>
  <div class="foot"><span>github.com/AbrarHayatNadim/CLRS_BOOK_IMPLEMENTATION</span><span>abrarhayatnadim.github.io/research/clrs</span></div>
</section>
<section class="slide" data-sec="20" data-notes="{esc(m['problem'].replace('<b>','').replace('</b>',''))}">
  <div class="top"><span class="tag">The problem</span><div class="dots"></div></div>
  <h2>{esc(m['problem_title'])}</h2>
  <div class="body"><div class="col w60"><figure><img src="{img(1)}" alt="The input"><figcaption>Figure 1. {st[0]['caption']}</figcaption></figure></div>
  <div class="col w40"><div class="cards" style="grid-template-columns:1fr;gap:1.2cqw">{cards}</div></div></div>
  <div class="foot"><span>Data: {esc(m.get('data_note', 'data/'))}</span><span>2</span></div>
</section>
<section class="slide" data-sec="20" data-notes="{esc(' '.join(a + ': ' + html.unescape(b).replace('<b>','').replace('</b>','') + '.' for a, b in m['idea']))}">
  <div class="top"><span class="tag">The idea</span><div class="dots"></div></div>
  <h2>{esc(m.get('idea_title', 'How it works'))}</h2>
  <div class="flow" style="margin-top:.5cqw">{flow}</div>
  <div class="body" style="margin-top:1.8cqw"><div class="col"><pre>{code_html(m['python_snippet'])}</pre></div></div>
  <div class="foot"><span>python/{esc(m['slug'])}.py follows the CLRS procedure</span><span>3</span></div>
</section>
<section class="slide" data-sec="25" data-notes="{esc(' '.join(html.unescape(s['caption']).replace('<b>','').replace('</b>','') for s in st[1:3]))}">
  <div class="top"><span class="tag o">Step by step</span><div class="dots"></div></div>
  <h2>{esc(m.get('walk_title', 'Watching it run on the real data'))}</h2>
  <div class="body">{walk}</div>
  <div class="foot"><span>Full animation: video/animation.html</span><span>4</span></div>
</section>
<section class="slide" data-sec="20" data-notes="{esc(html.unescape(m['result']).replace('<b>','').replace('</b>',''))}">
  <div class="top"><span class="tag g">Analysis</span><div class="dots"></div></div>
  <h2>Cost: {esc(m['complexity'].get('Worst case', m['complexity'].get('Time', next(iter(m['complexity'].values())))))}</h2>
  <div class="body"><div class="col"><table><tr><th>Measure</th><th>Value</th></tr>{rows}</table>
  <p style="margin-top:1cqw;font-size:1.4cqw">{esc(m['complexity'].get('notes', ''))}</p></div>
  <div class="col"><div class="q" style="font-size:1.8cqw">{m['result']}</div></div></div>
  <div class="foot"><span>Result printed by both implementations</span><span>5</span></div>
</section>
<section class="slide" data-sec="20" data-notes="The same algorithm in Python and Java, each with its own tests.">
  <div class="top"><span class="tag">Code</span><div class="dots"></div></div>
  <h2>Python and Java, same algorithm, same answer</h2>
  <div class="body"><div class="col"><div class="lang">Python</div><pre>{code_html(m['python_snippet'])}</pre></div>
  <div class="col"><div class="lang">Java</div><pre>{code_html(m['java_snippet'])}</pre></div></div>
  <div class="foot"><span>python/ and java/ folders, with tests</span><span>6</span></div>
</section>
<section class="slide" data-sec="20" data-notes="{esc(' '.join(a + '. ' + html.unescape(b).replace('<b>','').replace('</b>','') for a, b in m['takeaways'][:3]))}">
  <div class="top"><span class="tag">Takeaways</span><div class="dots"></div></div>
  <h2>{esc(m.get('takeaway_title', 'What to remember'))}</h2>
  <div class="cards" style="grid-template-columns:repeat(3,1fr)">{take}</div>
  <p><b>Used in:</b> {esc('; '.join(m['uses']))}.</p>
  <div class="foot"><span>Abrar Hayat Nadim &middot; abrarnadim247@gmail.com</span><span>7</span></div>
</section>'''
    out = tpl.replace("<!--SLIDES-->", sections).replace("__TITLE__", esc(f"{m['name']}: {m['problem_title']}"))
    p = folder / "docs" / "slides.html"
    p.write_text(out)
    return p


async def _pdf(slides: Path, out: Path):
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME)
        pg = await b.new_page(viewport={"width": 1280, "height": 720})
        await pg.goto(slides.as_uri())
        await pg.wait_for_timeout(500)
        await pg.pdf(path=str(out), width="13.333in", height="7.5in", print_background=True)
        await b.close()


def slides(folder: Path):
    m = meta_of(folder)
    p = build_slides(folder, m)
    asyncio.run(_pdf(p, folder / "docs" / "slides.pdf"))
    print(f"slides: {p} + slides.pdf")


# ------------------------------------------------------------------ page
def page(folder: Path, site: Path):
    m = meta_of(folder)
    slug = m["slug"].replace("_", "-")
    dst = site / "research" / "clrs" / slug
    (dst / "img").mkdir(parents=True, exist_ok=True)
    for f in (folder / "docs" / "img").glob("*"):
        shutil.copy(f, dst / "img" / f.name)
    shutil.copy(folder / "video" / f"{m['slug']}.mp4", dst / f"{m['slug']}.mp4")
    shutil.copy(folder / "video" / "animation.html", dst / "animation.html")
    s = (folder / "docs" / "slides.html").read_text()
    (dst / "slides.html").write_text(s)
    shutil.copy(folder / "docs" / "slides.pdf", dst / "slides.pdf")
    t = json.loads((folder / "video" / "trace.json").read_text())
    st = [x for x in t["steps"] if x["still"]]
    steps = "".join(f'<li><h3>{esc(x["phase"])}: {esc(x["title"])}</h3><p>{x["caption"]}</p>'
                    f'<figure class="fig"><img src="img/still_{k}.png" alt="{esc(x["phase"])}" loading="lazy"></figure></li>'
                    for k, x in enumerate(st, 1))
    crow = "".join(f'<tr><td>{esc(k)}</td><td class="n">{esc(v)}</td></tr>' for k, v in m["complexity"].items() if k != "notes")
    qa = "".join(f"<details class='qa'><summary>{esc(q)}</summary><div class='qa-a'><p>{a}</p></div></details>" for q, a in m["interview"])
    gh = f"https://github.com/AbrarHayatNadim/CLRS_BOOK_IMPLEMENTATION/tree/main/{m['folder']}"
    body = f'''  <header class="hero">
    <div class="wrap">
      <div class="crumbs"><a href="../../">Research projects</a> / <a href="../">CLRS, implemented</a> / {esc(m['name'])}</div>
      <h1>{esc(m['name'])}: {esc(m['problem_title'])}</h1>
      <div class="role">CLRS 4th ed., Section {esc(m['section'])} &middot; {esc(m['paradigm'])} &middot; Python and Java</div>
      <p class="tagline">{m['problem']}</p>
      <div class="btns"><a class="btn" href="#video">Watch the video</a><a class="btn ghost" href="slides.html">Slides</a>
        <a class="btn ghost" href="{gh}">Code on GitHub</a></div>
    </div>
  </header>
  <section class="block" id="video"><div class="wrap">
    <h2>Video</h2>
    <video controls preload="metadata" poster="img/poster.jpg" style="width:100%;max-width:960px;border-radius:12px;border:1px solid #e3e7ee;background:#000">
      <source src="{m['slug']}.mp4" type="video/mp4">Your browser can't play this video. <a href="{m['slug']}.mp4">Download the MP4</a>.</video>
    <p class="note">Generated from the algorithm's own run on the data. <a href="animation.html">Open the interactive version</a> to pause and scrub.</p>
  </div></section>
  <section class="block" id="how"><div class="wrap">
    <h2>How it works</h2>
    <div class="flow-list"><ol class="steps">{"".join(f"<li><h3>{esc(a)}</h3><p>{b}</p></li>" for a, b in m['idea'])}</ol></div>
  </div></section>
  <section class="block" id="walk"><div class="wrap"><h2>Step by step on the real data</h2><ol class="steps">{steps}</ol></div></section>
  <section class="block" id="analysis"><div class="wrap">
    <h2>Cost and result</h2>
    <div class="table-scroll"><table class="data"><tbody>{crow}</tbody></table></div>
    <p class="note">{esc(m['complexity'].get('notes', ''))}</p>
    <p class="prose"><strong>Result:</strong> {m['result']}</p>
    <p class="note"><strong>Where it is used:</strong> {esc('; '.join(m['uses']))}.</p>
  </div></section>
  <section class="block" id="slides"><div class="wrap">
    <h2>Explanation slides</h2>
    <p class="note">Use the arrow keys; press <b>N</b> for the speaker notes. <a href="slides.html">Open full screen</a> or <a href="slides.pdf" download>download the PDF</a>.</p>
    <iframe class="slides-frame" src="slides.html" title="{esc(m['name'])} slides" loading="lazy"></iframe>
  </div></section>
  <section class="block" id="interview"><div class="wrap"><h2>Interview questions</h2>{qa}</div></section>
  <section class="block" id="code"><div class="wrap">
    <h2>Run the code</h2>
    <div class="table-scroll"><table class="data"><tbody>
      <tr><td>Python 3.9+</td><td><code>{esc(m['run_python'])}</code></td></tr>
      <tr><td>Java 17+</td><td><code>{esc(m['run_java'])}</code></td></tr></tbody></table></div>
    <p class="note"><a href="{gh}">Source, tests and data on GitHub</a>.</p>
  </div></section>
'''
    tpl = (ENGINE / "page_template.html").read_text()
    out = (tpl.replace("__TITLE__", esc(f"{m['name']}: {m['problem_title']}"))
              .replace("__DESC__", esc(f"{m['name']} (CLRS {m['section']}) in Python and Java: {m['problem_title']}. Animated video and slides."))
              .replace("<!--BODY-->", body))
    (dst / "index.html").write_text(out)
    print(f"page: {dst}")


def readme(folder: Path):
    m = meta_of(folder)
    if (folder / "README.md").exists() and "<!-- generated -->" not in (folder / "README.md").read_text():
        return
    crow = "\n".join(f"| {k} | {v} |" for k, v in m["complexity"].items() if k != "notes")
    strip = lambda s: html.unescape(s).replace("<b>", "**").replace("</b>", "**").replace("<i>", "*").replace("</i>", "*")
    page_url = f"https://abrarhayatnadim.github.io/research/clrs/{m['slug'].replace('_', '-')}/"
    txt = f"""<!-- generated -->
# {m['name']}: {m['problem_title']} (CLRS 4th ed., §{m['section']})

**Paradigm:** {m['paradigm']} · ▶ **Video:** [{m['slug']}.mp4](video/{m['slug']}.mp4) · **Interactive:** [video/animation.html](video/animation.html) · **Slides:** [PDF](docs/slides.pdf) · [project page]({page_url})

## The real-world problem

{strip(m['problem'])}

![Input](docs/img/still_1.png)

## How it works

""" + "\n".join(f"{i}. **{a}:** {strip(b)}" for i, (a, b) in enumerate(m["idea"], 1)) + f"""

## Cost

| Measure | Value |
|---|---|
{crow}

{m['complexity'].get('notes', '')}

**Result on the data:** {strip(m['result'])}

## Run it

```bash
cd python && {m['run_python']} && python -m unittest -v test_{m['slug']}
cd java && {m['run_java']}
```

## Interview questions

""" + "\n".join(f"- **{q}** {strip(a)}" for q, a in m["interview"]) + f"""

## Where it is used

""" + "\n".join(f"- {u}" for u in m["uses"]) + "\n"
    (folder / "README.md").write_text(txt)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["check", "stills", "video", "slides", "page", "readme", "all"])
    ap.add_argument("folder")
    ap.add_argument("--site", default=str(REPO.parent / "abrarhayatnadim.github.io"))
    a = ap.parse_args()
    folder = Path(a.folder).resolve()
    if a.cmd in ("check", "all"):
        check(folder)
    if a.cmd in ("stills", "all"):
        stills(folder)
    if a.cmd in ("video", "all"):
        video(folder)
    if a.cmd in ("slides", "all"):
        slides(folder)
    if a.cmd in ("readme", "all"):
        readme(folder)
    if a.cmd in ("page", "all"):
        page(folder, Path(a.site))


if __name__ == "__main__":
    main()
