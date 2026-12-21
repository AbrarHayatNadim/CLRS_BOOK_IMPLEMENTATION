"""Rebuild the website's CLRS hub page (research/clrs/index.html) from catalog/algorithms.csv
and the finished algorithm folders.   python engine/build_hub.py --site ../abrarhayatnadim.github.io"""
import argparse
import csv
import html
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", default=str(REPO.parent / "abrarhayatnadim.github.io"))
    site = Path(ap.parse_args().site)
    rows = list(csv.DictReader(open(REPO / "catalog" / "algorithms.csv")))
    pages = {2: ("merge-sort", "Bank transactions from three branches into time order", "2.3")}
    for mp in (REPO / "algorithms").glob("*/meta.json"):
        m = json.loads(mp.read_text())
        if (site / "research" / "clrs" / m["slug"].replace("_", "-") / "index.html").exists():
            pages[m["id"]] = (m["slug"].replace("_", "-"), m["problem_title"], m["section"])
    done = len(pages)
    esc = html.escape
    trs, cards = [], []
    for x in rows:
        i = int(x["id"])
        if i in pages:
            name = f'<a href="{pages[i][0]}/">{esc(x["algorithm"])}</a>'
            st = '<span class="badge">Done</span>'
            cards.append(f'<li><a href="{pages[i][0]}/"><strong>{esc(x["algorithm"])}</strong></a> '
                         f'<span class="note">§{esc(pages[i][2])} · {esc(pages[i][1])}</span></li>')
        else:
            name, st = esc(x["algorithm"]), '<span class="badge soon">Planned</span>'
        q = esc((x["algorithm"] + " " + x["tags"] + " " + x["real_world_problem"] + " " + x["chapter_title"]).lower())
        trs.append(f'<tr data-q="{q}"><td class="n">{i}</td><td class="n">{x["chapter"]}</td><td>{name}<div class="note">{esc(x["tags"])}</div></td>'
                   f'<td>{esc(x["real_world_problem"])}</td><td>{st}</td></tr>')
    page = site / "research" / "clrs" / "index.html"
    s = page.read_text()
    a, b = s.index("<tbody>"), s.index("</tbody>")
    s = s[:a + 7] + "\n" + "\n".join(trs) + "\n        " + s[b:]
    a = s.index('<section class="block" id="done">')
    b = s.index('<section class="block" id="catalog">')
    s = s[:a] + f'''<section class="block" id="done">
    <div class="wrap">
      <h2>Done so far: {done} of {len(rows)}</h2>
      <div class="progress" style="height:10px;background:#e3e7ee;border-radius:5px;max-width:620px;margin:0 0 16px"><div style="height:10px;width:{100 * done / len(rows):.1f}%;background:#2f6b4f;border-radius:5px"></div></div>
      <ul class="done-list" style="columns:2;column-gap:40px;padding-left:18px;margin:0">{"".join(cards)}</ul>
    </div>
  </section>

  ''' + s[b:]
    page.write_text(s)
    idx = site / "research" / "index.html"
    t = idx.read_text()
    import re
    t = re.sub(r'<span class="badge">\d+ of 96 done</span>', f'<span class="badge">{done} of {len(rows)} done</span>', t)
    idx.write_text(t)
    print(f"hub: {done} of {len(rows)} done")


if __name__ == "__main__":
    main()
