"""Animation trace for the doubly linked list with sentinel, driven by the real LRU cache's hook."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "engine"))
sys.path.insert(0, str(HERE.parent / "python"))
from viz import Scene  # noqa: E402
from linked_list import CAPACITY, LRUCache, load  # noqa: E402

rows = load(HERE.parent / "data" / "quote_requests.csv")
Y, NW, NH, X0, DX = 300, 150, 72, 250, 240
s = Scene("Doubly linked list")
s.box("nil", 60, Y, "nil", sub="sentinel", w=110, h=NH, style="muted")
s.label("leg", 640, 560, "arrows above: next  ·  arrows below: prev  ·  front = most recent", size=14, anchor="middle",
        weight=600)
cur_edges = set()


def nid(key):
    return "N" + key.replace("/", "_")


def layout(L):
    """Place nodes in list order and redraw next/prev pointers (incl. the sentinel's)."""
    keys = L.keys()
    for k, key in enumerate(keys):
        s.set(nid(key), x=X0 + k * DX, y=Y)
    ids = ["nil"] + [nid(k) for k in keys]
    new = {}
    for a, b in zip(ids, ids[1:]):
        new[f"nx_{a}_{b}"] = (a, b, -16)            # a.next = b (drawn above)
        new[f"pv_{b}_{a}"] = (b, a, -16)            # b.prev = a (drawn below)
    if len(ids) > 1:
        bend = 50 + 45 * (len(ids) - 2)
        new[f"nx_{ids[-1]}_nil"] = (ids[-1], "nil", bend)   # last.next = nil, arc above
        new[f"pv_nil_{ids[-1]}"] = ("nil", ids[-1], bend)   # nil.prev = last, arc below
    for e in cur_edges - set(new):
        s.remove(e)
    for e, (a, b, bend) in new.items():
        if e not in cur_edges:
            s.edge(e, a, b, directed=True, bend=bend, style="muted" if e.startswith("pv") else None)
    cur_edges.clear(); cur_edges.update(new)


s.count(hits=0, misses=0, probes=0)
s.step(f"A remittance app shows FX quotes. Upstream quotes are slow, so it caches the <b>{CAPACITY} most recently used</b> "
       f"pairs. The recency order lives in a doubly linked list.", phase="Problem", title="LRU cache of FX quotes", dur=3.6,
       still=True)
s.step("The sentinel <i>nil</i> closes the list into a ring: nil.next is the front, nil.prev the back. "
       "Insert and delete never need special cases for the ends.", phase="Plan", title="A ring with a sentinel", dur=3.4)

ctx = {"k": 0, "row": None}
row_iter = iter(rows)


def hook(ev, key, node, L):
    rep = cache.report
    if ev in ("hit", "miss"):
        ctx["k"] += 1
        ctx["row"] = next(row_iter)
    t = ctx["row"]["time"]
    k = ctx["k"]
    s.count(hits=rep.hits, misses=rep.misses, probes=L.probes)
    ph, ti = f"Request {k}", f"{t} quote for {ctx['row']['pair']}"
    if ev == "hit":
        pos = L.keys().index(key) + 1
        s.set(nid(key), style="blue")
        s.pointer("ptr", nid(key), "hit")
        s.step(f"LIST-SEARCH walks from nil.next and finds <b>{key}</b> at position {pos}. Cache hit: serve "
               f"{node.value:.4f} with no upstream call.", phase=ph, title=ti, dur=2.4)
    elif ev == "front":
        s.remove("ptr")
        layout(L)
        s.set(nid(key), style="chosen")
        s.step(f"LIST-DELETE unlinks {key} and LIST-PREPEND puts it at the front: it is now the most recently used. "
               f"Both are O(1) pointer changes.", phase=ph, title=ti, dur=2.6, still=(k == 4))
        s.set(nid(key), style="default")
    elif ev == "miss":
        s.box(nid(key), 640 - NW / 2, 130, key, sub=f"fetching {ctx['row']['upstream_rate']}", w=NW, h=NH, style="active")
        s.step(f"LIST-SEARCH walks all {L.size} node{'s' if L.size != 1 else ''} back to nil: <b>miss</b>. "
               f"Fetch {key} from the upstream rate service.", phase=ph, title=ti, dur=2.2)
    elif ev == "evict":
        s.set(nid(key), style="red")
        s.pointer("ev", nid(key), "least recent", side="top", style="red")
        s.step(f"The cache already holds {CAPACITY}. The least recently used quote is nil.prev = <b>{key}</b>: "
               f"LIST-DELETE evicts it in O(1).", phase=ph, title=ti, dur=2.8, still=(len(rep.evicted) == 0))
        s.remove(nid(key), "ev")
    elif ev == "insert":
        layout(L)
        s.set(nid(key), sub=f"{node.value:.4f}", style="chosen")
        s.step(f"LIST-PREPEND links {key} in after nil: four pointer writes. It is now the front of the list.",
               phase=ph, title=ti, dur=2.2)
        s.set(nid(key), style="default")


cache = LRUCache(CAPACITY, on_step=hook)          # same steps as replay(), with the hook attached
for r in rows:
    cache.get(r["pair"], lambda _k, r=r: float(r["upstream_rate"]))
c = cache
rep = c.report
for key in c.L.keys():
    s.set(nid(key), style="done")
s.count(hits=rep.hits, misses=rep.misses, probes=c.L.probes)
s.step(f"After 10 requests: <b>{rep.hits} hits, {rep.misses} misses</b>, evicted {' and '.join(rep.evicted)}. "
       f"Front to back: {', '.join(c.L.keys())}.", phase="Done", title="Cache after the morning rush", dur=4.5, still=True)

meta = json.loads((HERE.parent / "meta.json").read_text())
s.save(HERE / "trace.json", meta)
