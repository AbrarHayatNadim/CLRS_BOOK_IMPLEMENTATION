"""viz: record an algorithm's run as an animation trace.

An algorithm's trace script builds a Scene, places elements (boxes, nodes,
edges, labels, pointers), and calls scene.step(...) each time something worth
showing happens. The player (engine/player.html) animates between steps:
elements glide to new positions, fade in and out, and change colour.

Canvas: 1280 x 720. Content area: y 90-570 (header above, caption below).

Styles (fill/stroke presets): "default", "active" (orange: being compared or
processed), "chosen" (orange fill: just selected/moved), "done" (green:
final), "muted" (grey: discarded or out of scope), "blue" (highlight 2),
"red" (error/conflict).

Usage:
    from viz import Scene, row_x
    s = Scene("Insertion sort", meta_path)
    for i, v in enumerate(a): s.box(f"c{i}", row_x(len(a), i), 300, str(v))
    s.step("Start: the array as it arrived.", phase="Problem", still=True)
    ...
    s.save("video/trace.json")
"""
from __future__ import annotations

import copy
import json
import math
from pathlib import Path

W, H = 1280, 720
TOP, BOTTOM = 90, 570


def row_x(n: int, i: int, w: int = 110, gap: int = 12, x0: float | None = None) -> float:
    """Left x of item i in a centred row of n boxes of width w."""
    total = n * w + (n - 1) * gap
    left = (W - total) / 2 if x0 is None else x0
    return left + i * (w + gap)


def fit_width(n: int, max_w: int = 110, gap: int = 12, span: int = 1180) -> int:
    """Largest box width (<= max_w) so n boxes fit in span."""
    return int(min(max_w, (span - (n - 1) * gap) / max(n, 1)))


def circle_layout(ids, cx=W / 2, cy=330, r=210, start=-math.pi / 2):
    n = len(ids)
    return {v: (cx + r * math.cos(start + 2 * math.pi * k / n), cy + r * math.sin(start + 2 * math.pi * k / n))
            for k, v in enumerate(ids)}


def tree_layout(root, children, y0=120, dy=95, x_left=60, x_right=W - 60):
    """Tidy-ish layout: leaves spread evenly, parents centred over children.
    children: dict node -> list of child nodes (None entries allowed for gaps)."""
    pos, order = {}, []

    def leaves(v):
        kids = [c for c in children.get(v, []) if c is not None]
        if not kids:
            order.append(v)
            return
        for c in children.get(v, []):
            if c is not None:
                leaves(c)
    leaves(root)
    step = (x_right - x_left) / max(len(order), 1)
    for k, v in enumerate(order):
        pos[v] = [x_left + step * (k + 0.5), None]

    def place(v, depth):
        kids = [c for c in children.get(v, []) if c is not None]
        for c in kids:
            place(c, depth + 1)
        if kids:
            pos[v] = [sum(pos[c][0] for c in kids) / len(kids), None]
        pos[v][1] = y0 + depth * dy
    place(root, 0)
    return {k: (x, y) for k, (x, y) in pos.items()}


class Scene:
    def __init__(self, title: str, subtitle: str = ""):
        self.title, self.subtitle = title, subtitle
        self.el: dict[str, dict] = {}
        self.steps: list[dict] = []
        self.counters: dict[str, object] = {}
        self._order: list[str] = []

    # ---------------------------------------------------------------- elements
    def _put(self, id, **p):
        if id not in self.el:
            self._order.append(id)
            self.el[id] = {"id": id, "o": 1}
        self.el[id].update({k: v for k, v in p.items() if v is not None})
        return self

    def box(self, id, x, y, text="", sub=None, w=110, h=64, style=None, tag=None):
        """Rounded card. text = big label, sub = small line, tag = tiny corner label."""
        return self._put(id, kind="box", x=x, y=y, w=w, h=h, text=str(text), sub=sub, style=style, tag=tag)

    def node(self, id, x, y, text="", sub=None, r=26, style=None):
        """Circle centred on (x, y), for graph and tree vertices."""
        return self._put(id, kind="node", x=x, y=y, r=r, text=str(text), sub=sub, style=style)

    def edge(self, id, a, b, label=None, directed=False, style=None, width=None, bend=0):
        """Line between two elements (by id). bend curves it (pixels)."""
        return self._put(id, kind="edge", a=a, b=b, label=label, directed=directed, style=style, width=width, bend=bend)

    def label(self, id, x, y, text, size=16, style=None, anchor="start", weight=500):
        return self._put(id, kind="label", x=x, y=y, text=str(text), size=size, style=style, anchor=anchor, weight=weight)

    def pointer(self, id, target, text="", side="top", style="active"):
        """Small triangle with a label pointing at another element."""
        return self._put(id, kind="ptr", target=target, text=text, side=side, style=style)

    def rect(self, id, x, y, w, h, style="muted", label=None):
        """Background region (e.g. a group or a window)."""
        return self._put(id, kind="rect", x=x, y=y, w=w, h=h, style=style, label=label)

    def set(self, id, **p):
        """Change properties of an existing element (x, y, text, sub, style, ...)."""
        if id not in self.el:
            raise KeyError(id)
        self.el[id].update(p)
        return self

    def hide(self, *ids):
        for id in ids:
            if id in self.el:
                self.el[id]["o"] = 0
        return self

    def show(self, *ids):
        for id in ids:
            if id in self.el:
                self.el[id]["o"] = 1
        return self

    def remove(self, *ids):
        """Fade out now and forget after this step."""
        for id in ids:
            if id in self.el:
                self.el[id]["o"] = 0
                self.el[id]["_drop"] = True
        return self

    def style_all(self, style, kinds=("box", "node")):
        for e in self.el.values():
            if e.get("kind") in kinds and e.get("o", 1):
                e["style"] = style
        return self

    def count(self, **kv):
        """Update the counters shown top right, e.g. s.count(comparisons=3)."""
        self.counters.update(kv)
        return self

    # ------------------------------------------------------------------ steps
    def step(self, caption: str, phase: str = "", title: str = "", dur: float = 1.8, still: bool = False):
        """Freeze the current state as one animation step.

        caption: one or two sentences shown at the bottom (simple HTML: <b>, <i>).
        phase: short tag shown top left ("Problem", "Divide", "Relax", "Done").
        title: header text; defaults to the previous step's title.
        still: mark this step for a still image used on slides and the web page.
        """
        if not title and self.steps:
            title = self.steps[-1]["title"]
        if not phase and self.steps:
            phase = self.steps[-1]["phase"]
        els = [copy.deepcopy(self.el[i]) for i in self._order if i in self.el]
        self.steps.append({"caption": caption, "phase": phase, "title": title or self.title, "dur": dur,
                           "still": still, "counters": dict(self.counters), "els": els})
        for i in [i for i in self._order if self.el.get(i, {}).get("_drop")]:
            del self.el[i]
        self._order = [i for i in self._order if i in self.el]
        return self

    def save(self, path, meta: dict | None = None):
        if len(self.steps) < 3:
            raise ValueError("A trace needs at least 3 steps.")
        if not any(s["still"] for s in self.steps):
            raise ValueError("Mark at least one step with still=True.")
        out = {"title": self.title, "subtitle": self.subtitle, "steps": self.steps, "meta": meta or {}}
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).write_text(json.dumps(out, ensure_ascii=False))
        total = sum(s["dur"] for s in self.steps)
        print(f"trace: {len(self.steps)} steps, {total:.0f}s of animation -> {path}")
