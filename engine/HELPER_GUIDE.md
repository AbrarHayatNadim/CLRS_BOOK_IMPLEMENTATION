# Guide: adding one CLRS algorithm

Every algorithm gets the same package. The reference example is
`algorithms/ch02_insertion_sort/`: read all its files before you start, and copy its structure exactly.

## 1. Folder

`algorithms/chNN_<slug>/` (NN = two-digit chapter, slug = lowercase_with_underscores; e.g. `ch22_dijkstra`).

```
meta.json
python/<slug>.py            implementation + main() that solves the real-world problem and prints the result
python/test_<slug>.py       unittest tests
java/<Class>.java           same algorithm in Java 17+, main(String[] args) solves the same problem, same output numbers
java/<Class>Test.java       dependency-free tests: main() with check(...) assertions, prints "All N checks passed."
data/<file>.csv|.json|.txt  small, realistic real-world input (both languages read the same file)
video/trace.py              builds the animation from a run of the Python implementation
```

Do NOT create README.md, docs/, slides, mp4 or web pages: `engine/make.py` generates them.

## 2. Implementation rules

- Follow the CLRS 4th-edition procedure: same structure, same procedure names in comments
  (e.g. `# CLRS: RELAX(u, v, w)`), section number in the module docstring. Write your own code; never copy the book's text.
- Python: standard library only (no numpy, no pip installs; the network is off). Java: JDK only, no JUnit.
- Use **0-based indexing** in code; mention CLRS 1-based indices in comments where helpful.
- The `main()` of both languages must read the file in `data/` (Java: path from `args[0]`, default `../data/<file>`)
  and print the same key numbers (result values, counts).
- Expose an optional observer hook in the Python implementation (like `on_step(event, ...)` in insertion sort)
  so `video/trace.py` animates the *real* run rather than a re-implementation. If a hook is awkward, the trace may
  re-run the algorithm step by step, but the final numbers must equal the implementation's.

## 3. Real-world problem

- Concrete and believable; finance, banking, operations, logistics, health and Malaysia/Bangladesh settings are welcome
  (the author is a finance-automation engineer applying for PhDs). Start from the problem in `catalog/algorithms.csv`; improve it if you can.
- Data must be small enough to animate clearly: typically 5–10 items, 5–8 graph vertices, a DP table up to about 6×8,
  strings up to about 20 characters. Label data as illustrative when it is invented.
- No real people's personal data; company names are fine for public market data contexts, but say the numbers are illustrative.

## 4. Tests (both languages)

Cover: edge cases (empty, one item, duplicates as relevant), a randomized or exhaustive comparison against a
brute-force or library reference (seeded), any special property (stability, invariants such as red-black
properties, heap property, flow conservation, optimality vs brute force), and the real-world data's exact expected output.
Python and Java must agree on the real-world numbers.

## 5. Animation trace (`video/trace.py`)

Copy the header of `algorithms/ch02_insertion_sort/video/trace.py` (sys.path setup) and use `engine/viz.py`:

- Elements: `box` (cards for array items, table cells), `node` (graph/tree vertices), `edge` (between ids; `directed`,
  `label`, `bend` for parallel edges), `label` (free text), `pointer` (triangle + text above/below an element), `rect`
  (background region, e.g. a window, a bucket, a sorted prefix).
- Styles: `default`, `active` (being examined), `chosen` (just selected/moved), `done` (final), `muted`, `blue`, `red`.
- Layout helpers: `row_x`, `fit_width`, `circle_layout`, `tree_layout`. Canvas is 1280×720; keep content between y≈90 and y≈570
  (the header is above, the caption box below). Keep boxes ≥ 60 px wide and text short.
- `s.count(name=value)` sets counters shown top right (comparisons, cost, distance...).
- `s.step(caption, phase=..., title=..., dur=..., still=...)`:
  - caption: 1–2 plain sentences explaining *why* this step happens, in terms of the real problem; `<b>` for the key value, `<i>` for names.
  - first step: phase "Problem", the input, `still=True`; last step: phase "Done" with the answer, `still=True`.
  - mark 3–5 steps `still=True` in total (they become figures on slides and the page; the 2nd and 3rd stills appear on the "Step by step" slide).
  - durations 1.2–3.5 s; total animation **40–90 s** (make.py warns above 110 s). Summarise repetitive parts (show a few
    iterations in detail, then fast-forward with one step).
- End with `s.save(HERE / "trace.json", json.loads((HERE.parent / "meta.json").read_text()))`.

## 6. meta.json

Copy `algorithms/ch02_insertion_sort/meta.json` and fill every field:
`id` (catalogue id), `slug`, `name`, `chapter`, `section` (e.g. "22.3"), `paradigm`, `java_class`, `problem_title` (short),
`hook` (one line), `problem` (2–3 sentences, may use `<b>`), `problem_points` (3 × [title, text]), `data_note`, `idea_title`,
`idea` (3–4 × [short name, one sentence]), `complexity` (object of label → value, e.g. "Worst case": "Θ(E lg V)", plus "notes"),
`uses` (3 real uses), `result` (the printed answer on the data, with `<b>`), `python_snippet` and `java_snippet`
(8–10 line core loop, plain text), `run_python`, `run_java`, `takeaway_title`, `takeaways` (3 × [title, text]),
`interview` (4–6 × [question, answer] that a PhD supervisor or interviewer might ask).

Facts must be correct: complexities as in CLRS; "uses" must be real, well-known applications; never invent citations.

## 7. Check your work

```
python engine/make.py check  algorithms/<folder>    # runs Python tests, compiles and runs Java + Java tests, builds the trace
python engine/make.py stills algorithms/<folder>    # renders docs/img/still_*.png
```

Then LOOK at every `docs/img/still_*.png` and `docs/img/still_*_c.png` with the Read tool: no overlaps, no text running out of boxes,
nothing off-canvas, captions readable, the picture explains the step. Fix and re-run until clean.

Do not run `make.py video`, `slides` or `page`, do not touch `catalog/`, `README.md`, `engine/` or other algorithms' folders,
and do not commit or push. Report back: folders created, test results, total animation seconds, and anything uncertain.
