"""Catalogue of the algorithms in CLRS, 4th edition (2022), print chapters 1-35.

Counting rule: one entry per named algorithm or data structure that the main
text presents (usually with pseudocode). Helper procedures that only serve one
algorithm (e.g. MERGE for MERGE-SORT, MAX-HEAPIFY for HEAPSORT, RELAX) are
listed inside that algorithm's entry, not counted separately. Exercises,
problems and the online-only chapters (Fibonacci heaps, van Emde Boas trees,
computational geometry) are not counted.

Writes catalog/algorithms.csv and the catalogue section of README.md.
"""
import csv
from pathlib import Path

DONE = {"Merge sort": "algorithms/ch02_merge_sort"}

# (chapter, chapter title, algorithm, procedures, paradigm tags, real-world problem)
A = [
 (2, "Getting Started", "Insertion sort", "INSERTION-SORT", "incremental; sorting",
  "Keep a small, nearly sorted list in order as items arrive, e.g. re-ranking a trader's watch list after each price tick."),
 (2, "Getting Started", "Merge sort", "MERGE-SORT, MERGE", "divide-and-conquer; sorting; stable",
  "Put a day's bank transactions from several branches into time order for reconciliation, keeping ties in arrival order."),
 (4, "Divide-and-Conquer", "Standard matrix multiplication", "MATRIX-MULTIPLY", "brute force; matrices",
  "Compute a portfolio's exposures: holdings matrix times risk-factor loadings."),
 (4, "Divide-and-Conquer", "Recursive matrix multiplication", "MATRIX-MULTIPLY-RECURSIVE", "divide-and-conquer; matrices",
  "Multiply large blocked matrices in cache-friendly pieces, e.g. image filters on big satellite tiles."),
 (4, "Divide-and-Conquer", "Strassen's algorithm", "STRASSEN", "divide-and-conquer; matrices",
  "Speed up very large dense matrix products in scientific computing and graphics pipelines."),
 (5, "Probabilistic Analysis and Randomized Algorithms", "Hiring problem (randomized)", "HIRE-ASSISTANT, RANDOMIZED-HIRE-ASSISTANT", "randomized; probabilistic analysis",
  "Estimate how many times a recruiter will replace a contractor when candidates arrive in random order."),
 (5, "Probabilistic Analysis and Randomized Algorithms", "Random permutation (Fisher-Yates)", "RANDOMLY-PERMUTE", "randomized",
  "Shuffle survey questions or A/B test assignments fairly, or shuffle a playlist."),
 (5, "Probabilistic Analysis and Randomized Algorithms", "Online hiring (secretary problem)", "ONLINE-MAXIMUM", "online; randomized",
  "Decide when to accept a rental-flat offer when offers come one at a time and refusals are final."),
 (6, "Heapsort", "Heapsort", "MAX-HEAPIFY, BUILD-MAX-HEAP, HEAPSORT", "sorting; heap",
  "Sort sensor readings in place on a memory-limited embedded device with a guaranteed O(n lg n)."),
 (6, "Heapsort", "Priority queue (binary heap)", "MAX-HEAP-INSERT, MAX-HEAP-EXTRACT-MAX, MAX-HEAP-INCREASE-KEY", "data structure; heap",
  "Serve hospital emergency patients by triage priority, or schedule jobs on a server."),
 (7, "Quicksort", "Quicksort", "QUICKSORT, PARTITION", "divide-and-conquer; sorting",
  "Fast in-memory sorting of product prices for an online shop's 'sort by price' button."),
 (7, "Quicksort", "Randomized quicksort", "RANDOMIZED-QUICKSORT, RANDOMIZED-PARTITION", "divide-and-conquer; randomized; sorting",
  "Sort data that may arrive already ordered (e.g. timestamps) without hitting the worst case."),
 (8, "Sorting in Linear Time", "Counting sort", "COUNTING-SORT", "sorting; linear time; stable",
  "Sort exam scores (0-100) for thousands of students in linear time."),
 (8, "Sorting in Linear Time", "Radix sort", "RADIX-SORT", "sorting; linear time",
  "Sort millions of fixed-length IDs (phone numbers, account numbers, postcodes)."),
 (8, "Sorting in Linear Time", "Bucket sort", "BUCKET-SORT", "sorting; linear time",
  "Sort uniformly spread values such as normalised risk scores in [0, 1)."),
 (9, "Medians and Order Statistics", "Simultaneous minimum and maximum", "MINIMUM (with pairwise min-max)", "order statistics",
  "Find a stock's daily low and high from tick data with about 1.5n comparisons."),
 (9, "Medians and Order Statistics", "Randomized select", "RANDOMIZED-SELECT", "divide-and-conquer; randomized; order statistics",
  "Find the median house price in a city without sorting all listings."),
 (9, "Medians and Order Statistics", "Deterministic linear-time select", "SELECT", "divide-and-conquer; order statistics",
  "Find the 99th-percentile server response time with a worst-case linear guarantee."),
 (10, "Elementary Data Structures", "Stack", "STACK-EMPTY, PUSH, POP", "data structure",
  "Undo/redo in an editor; matching brackets in a formula parser."),
 (10, "Elementary Data Structures", "Queue", "ENQUEUE, DEQUEUE", "data structure",
  "First-come-first-served customer-support tickets or print jobs."),
 (10, "Elementary Data Structures", "Linked list (doubly linked, with sentinel)", "LIST-SEARCH, LIST-PREPEND, LIST-INSERT, LIST-DELETE", "data structure",
  "Browser back/forward history; an LRU cache's recency list."),
 (10, "Elementary Data Structures", "Rooted trees (left-child, right-sibling)", "tree representation", "data structure; trees",
  "Represent an organisation chart or a file system with any number of children per node."),
 (11, "Hash Tables", "Direct-address table", "DIRECT-ADDRESS-SEARCH/INSERT/DELETE", "data structure; hashing",
  "Look up seat bookings by seat number in a small theatre."),
 (11, "Hash Tables", "Hashing with chaining", "CHAINED-HASH-INSERT/SEARCH/DELETE", "data structure; hashing",
  "Look up customer records by email address in constant expected time."),
 (11, "Hash Tables", "Hash functions (division, multiplication, universal)", "h(k) = k mod m, multiply-shift, universal families", "hashing; randomized",
  "Spread user IDs evenly across database shards and resist adversarial keys."),
 (11, "Hash Tables", "Open addressing", "HASH-INSERT, HASH-SEARCH (double hashing)", "data structure; hashing",
  "Memory-compact symbol tables inside compilers."),
 (11, "Hash Tables", "Linear probing", "LINEAR-PROBING-HASH-DELETE", "data structure; hashing",
  "Cache-friendly hash maps in high-throughput systems (e.g. in-memory key-value stores)."),
 (12, "Binary Search Trees", "Binary search tree", "TREE-SEARCH, TREE-MINIMUM, TREE-SUCCESSOR, TREE-INSERT, TRANSPLANT, TREE-DELETE", "data structure; trees",
  "Keep a dictionary of words in sorted order with search, insert and delete."),
 (12, "Binary Search Trees", "Inorder tree walk", "INORDER-TREE-WALK", "trees; traversal",
  "Print all accounts in sorted order of account number from a BST index."),
 (13, "Red-Black Trees", "Red-black tree", "LEFT-ROTATE, RB-INSERT, RB-INSERT-FIXUP, RB-DELETE, RB-DELETE-FIXUP", "data structure; balanced trees",
  "An order book keeping buy and sell orders sorted by price with O(lg n) updates (as in Java's TreeMap)."),
 (14, "Dynamic Programming", "Rod cutting", "CUT-ROD, MEMOIZED-CUT-ROD, BOTTOM-UP-CUT-ROD", "dynamic programming",
  "Cut steel bars, timber or fabric into lengths that maximise revenue."),
 (14, "Dynamic Programming", "Matrix-chain multiplication", "MATRIX-CHAIN-ORDER, PRINT-OPTIMAL-PARENS", "dynamic programming; matrices",
  "Choose the cheapest order to multiply a chain of matrices in a graphics or ML pipeline; query-plan join ordering is a close cousin."),
 (14, "Dynamic Programming", "Longest common subsequence", "LCS-LENGTH, PRINT-LCS", "dynamic programming; strings",
  "Diff two versions of a contract or source file; compare DNA sequences."),
 (14, "Dynamic Programming", "Optimal binary search tree", "OPTIMAL-BST", "dynamic programming; trees",
  "Build a lookup tree for a spell-checker where frequent words are found fastest."),
 (15, "Greedy Algorithms", "Activity selection", "RECURSIVE-ACTIVITY-SELECTOR, GREEDY-ACTIVITY-SELECTOR", "greedy; scheduling",
  "Book the most meetings into one conference room."),
 (15, "Greedy Algorithms", "Fractional knapsack", "greedy by value/weight", "greedy",
  "Load a cargo plane with divisible goods (grain, fuel) to maximise value."),
 (15, "Greedy Algorithms", "Huffman codes", "HUFFMAN", "greedy; compression",
  "Compress text or log files (used inside ZIP/DEFLATE and JPEG)."),
 (15, "Greedy Algorithms", "Offline caching (furthest-in-future)", "furthest-in-future eviction", "greedy; caching",
  "Compute the best possible cache hit rate from a recorded access trace, as a benchmark for real cache policies."),
 (16, "Amortized Analysis", "Multipop stack", "MULTIPOP", "amortized analysis",
  "Cancel the last k orders in a trading session; show the average cost is still O(1)."),
 (16, "Amortized Analysis", "Binary counter", "INCREMENT", "amortized analysis",
  "Version counters and odometers: why incrementing is O(1) on average."),
 (16, "Amortized Analysis", "Dynamic tables (doubling and halving)", "TABLE-INSERT, TABLE-DELETE", "amortized analysis; data structure",
  "Growable arrays such as Python lists and Java ArrayList."),
 (17, "Augmenting Data Structures", "Order-statistic tree", "OS-SELECT, OS-RANK", "data structure; augmented trees",
  "Live leaderboard: a player's rank, or who is k-th, after every score update."),
 (17, "Augmenting Data Structures", "Interval tree", "INTERVAL-SEARCH", "data structure; augmented trees",
  "Find meetings or hotel bookings that overlap a requested time slot."),
 (18, "B-Trees", "B-tree", "B-TREE-SEARCH, B-TREE-CREATE, B-TREE-SPLIT-CHILD, B-TREE-INSERT", "data structure; external memory",
  "Database and file-system indexes on disk (MySQL InnoDB, NTFS, many others use B-tree variants)."),
 (19, "Data Structures for Disjoint Sets", "Disjoint-set forest (union by rank, path compression)", "MAKE-SET, UNION, LINK, FIND-SET", "data structure; union-find",
  "Merge duplicate customer records that share an email or phone number (entity resolution)."),
 (19, "Data Structures for Disjoint Sets", "Connected components with disjoint sets", "CONNECTED-COMPONENTS, SAME-COMPONENT", "graphs; union-find",
  "Group accounts linked by shared devices into fraud rings."),
 (20, "Elementary Graph Algorithms", "Breadth-first search", "BFS, PRINT-PATH", "graphs; traversal",
  "Fewest connections between two people in a social network; fewest hops in a network."),
 (20, "Elementary Graph Algorithms", "Depth-first search", "DFS, DFS-VISIT", "graphs; traversal",
  "Detect circular references between spreadsheet cells or software modules."),
 (20, "Elementary Graph Algorithms", "Topological sort", "TOPOLOGICAL-SORT", "graphs; DAG",
  "Order build steps, course prerequisites or ETL jobs so every dependency runs first."),
 (20, "Elementary Graph Algorithms", "Strongly connected components", "STRONGLY-CONNECTED-COMPONENTS", "graphs",
  "Find groups of accounts that all send money to each other (circular payments, a money-laundering signal)."),
 (21, "Minimum Spanning Trees", "Kruskal's algorithm", "MST-KRUSKAL", "graphs; greedy; MST",
  "Lay fibre-optic cable to connect towns at least total cost."),
 (21, "Minimum Spanning Trees", "Prim's algorithm", "MST-PRIM", "graphs; greedy; MST",
  "Design a minimum-cost electrical or water network from a central plant."),
 (22, "Single-Source Shortest Paths", "Bellman-Ford", "BELLMAN-FORD, INITIALIZE-SINGLE-SOURCE, RELAX", "graphs; shortest paths; DP",
  "Detect currency-arbitrage loops (negative cycles in log exchange rates)."),
 (22, "Single-Source Shortest Paths", "Shortest paths in a DAG", "DAG-SHORTEST-PATHS", "graphs; shortest paths; DAG",
  "Critical path of a construction project (PERT): the longest chain of dependent tasks."),
 (22, "Single-Source Shortest Paths", "Dijkstra's algorithm", "DIJKSTRA", "graphs; shortest paths; greedy",
  "Fastest route in a navigation app or delivery routing."),
 (22, "Single-Source Shortest Paths", "Difference constraints", "constraint graph + BELLMAN-FORD", "graphs; shortest paths",
  "Schedule tasks with 'at least / at most k hours apart' rules, e.g. shift or exam timetabling."),
 (23, "All-Pairs Shortest Paths", "APSP by repeated squaring", "EXTEND-SHORTEST-PATHS, SLOW-APSP, FASTER-APSP", "graphs; DP; matrices",
  "Travel-time table between every pair of cities in a region."),
 (23, "All-Pairs Shortest Paths", "Floyd-Warshall", "FLOYD-WARSHALL", "graphs; DP",
  "Distance matrix between all warehouses for logistics planning."),
 (23, "All-Pairs Shortest Paths", "Transitive closure", "TRANSITIVE-CLOSURE", "graphs; DP",
  "Who can, directly or indirectly, approve whom in an access-control hierarchy."),
 (23, "All-Pairs Shortest Paths", "Johnson's algorithm", "JOHNSON", "graphs; shortest paths",
  "All-pairs routing costs on large sparse networks with some negative costs (rebates, credits)."),
 (24, "Maximum Flow", "Ford-Fulkerson method", "FORD-FULKERSON", "graphs; network flow",
  "Maximum throughput of goods through a supply network with capacity limits."),
 (24, "Maximum Flow", "Edmonds-Karp", "FORD-FULKERSON with BFS augmenting paths", "graphs; network flow",
  "Maximum data throughput between two data centres through a network of links."),
 (24, "Maximum Flow", "Maximum bipartite matching via flow", "flow network construction", "graphs; network flow; matching",
  "Match delivery drivers to orders they are qualified for, as many as possible."),
 (25, "Matchings in Bipartite Graphs", "Hopcroft-Karp", "HOPCROFT-KARP", "graphs; matching",
  "Large-scale assignment of students to project slots they applied for."),
 (25, "Matchings in Bipartite Graphs", "Gale-Shapley stable marriage", "GALE-SHAPLEY", "graphs; matching; stable matching",
  "Match medical residents to hospitals (as in the US National Resident Matching Program)."),
 (25, "Matchings in Bipartite Graphs", "Hungarian algorithm (assignment problem)", "HUNGARIAN", "graphs; matching; optimisation",
  "Assign auditors to client sites to minimise total travel cost."),
 (26, "Parallel Algorithms", "Parallel Fibonacci (fork-join)", "P-FIB", "parallel",
  "Teaching example of fork-join parallelism; the same pattern parallelises recursive pricing models."),
 (26, "Parallel Algorithms", "Parallel matrix multiplication", "P-MATRIX-MULTIPLY, P-MATRIX-MULTIPLY-RECURSIVE", "parallel; matrices",
  "Multi-core risk calculations on large covariance matrices."),
 (26, "Parallel Algorithms", "Parallel merge sort", "P-MERGE-SORT, P-MERGE", "parallel; divide-and-conquer; sorting",
  "Sort billions of log records on a multi-core server."),
 (27, "Online Algorithms", "Waiting for an elevator (rent-or-buy)", "competitive analysis", "online",
  "Decide whether to keep renting cloud servers or buy them, without knowing future demand."),
 (27, "Online Algorithms", "Move-to-front list", "MOVE-TO-FRONT", "online; self-organising lists",
  "Keep recently used contacts or commands at the top of a list."),
 (27, "Online Algorithms", "Online caching (LRU, randomized marking)", "LRU, RANDOMIZED-MARKING", "online; caching; randomized",
  "Web-browser and CDN cache eviction."),
 (28, "Matrix Operations", "LU / LUP decomposition and solving", "LU-DECOMPOSITION, LUP-DECOMPOSITION, LUP-SOLVE", "numerical; matrices",
  "Solve circuit or structural-engineering equation systems; repeated solves in finance models."),
 (28, "Matrix Operations", "Matrix inversion via LUP", "inversion using LUP-SOLVE", "numerical; matrices",
  "Invert a covariance matrix for portfolio optimisation."),
 (28, "Matrix Operations", "Least-squares approximation", "normal equations / pseudoinverse", "numerical; regression",
  "Fit a trend line to monthly sales or a yield curve to bond prices."),
 (30, "Polynomials and the FFT", "Fast Fourier transform", "RECURSIVE-FFT", "divide-and-conquer; signal processing",
  "Audio equalisers, image compression and fast multiplication of very large numbers."),
 (31, "Number-Theoretic Algorithms", "Euclid's algorithm", "EUCLID", "number theory",
  "Simplify fractions; find a common cycle length for recurring payments."),
 (31, "Number-Theoretic Algorithms", "Extended Euclid", "EXTENDED-EUCLID", "number theory",
  "Compute modular inverses for RSA keys."),
 (31, "Number-Theoretic Algorithms", "Modular linear equation solver", "MODULAR-LINEAR-EQUATION-SOLVER", "number theory",
  "Solve check-digit and calendar problems (e.g. which weekday a date falls on)."),
 (31, "Number-Theoretic Algorithms", "Modular exponentiation", "MODULAR-EXPONENTIATION", "number theory; repeated squaring",
  "The core operation behind HTTPS encryption and digital signatures."),
 (31, "Number-Theoretic Algorithms", "RSA public-key cryptosystem", "key generation, encryption, decryption", "number theory; cryptography",
  "Encrypt and sign messages, e.g. software-update signatures."),
 (31, "Number-Theoretic Algorithms", "Miller-Rabin primality test", "WITNESS, MILLER-RABIN", "number theory; randomized",
  "Generate large primes for cryptographic keys."),
 (32, "String Matching", "Naive string matching", "NAIVE-STRING-MATCHER", "strings",
  "Find a keyword in a short document."),
 (32, "String Matching", "Rabin-Karp", "RABIN-KARP-MATCHER", "strings; hashing",
  "Plagiarism detection: search for many phrases at once."),
 (32, "String Matching", "Finite-automaton matching", "FINITE-AUTOMATON-MATCHER, COMPUTE-TRANSITION-FUNCTION", "strings; automata",
  "Network intrusion detection scanning packet streams for a signature."),
 (32, "String Matching", "Knuth-Morris-Pratt", "KMP-MATCHER, COMPUTE-PREFIX-FUNCTION", "strings",
  "Search logs for an error pattern in one pass without backtracking."),
 (32, "String Matching", "Suffix array and LCP array", "COMPUTE-SUFFIX-ARRAY, COMPUTE-LCP", "strings",
  "Full-text search indexes and finding repeated sequences in genomes."),
 (33, "Machine-Learning Algorithms", "k-means clustering", "Lloyd's procedure", "machine learning; clustering",
  "Segment bank customers by spending behaviour."),
 (33, "Machine-Learning Algorithms", "Weighted majority (multiplicative weights)", "WEIGHTED-MAJORITY", "machine learning; online",
  "Combine several analysts' or models' daily market predictions, trusting the accurate ones more."),
 (33, "Machine-Learning Algorithms", "Gradient descent", "GRADIENT-DESCENT (and constrained/stochastic variants)", "machine learning; optimisation",
  "Train a credit-risk logistic regression model."),
 (35, "Approximation Algorithms", "Approximate vertex cover", "APPROX-VERTEX-COVER", "approximation; graphs",
  "Place the fewest security cameras so every corridor is watched (within 2x of optimal)."),
 (35, "Approximation Algorithms", "Approximate travelling salesperson (metric)", "APPROX-TSP-TOUR", "approximation; graphs",
  "Plan a delivery van's round trip within 2x of the shortest tour."),
 (35, "Approximation Algorithms", "Greedy set cover", "GREEDY-SET-COVER", "approximation; greedy",
  "Choose the fewest suppliers that together stock every required part."),
 (35, "Approximation Algorithms", "Randomized MAX-3-CNF satisfiability", "random assignment", "approximation; randomized",
  "Quickly satisfy most scheduling constraints when satisfying all is too hard."),
 (35, "Approximation Algorithms", "Weighted vertex cover by LP rounding", "APPROX-MIN-WEIGHT-VC", "approximation; linear programming",
  "Cheapest set of inspection points covering every pipeline segment."),
 (35, "Approximation Algorithms", "Subset sum (exact and approximation scheme)", "EXACT-SUBSET-SUM, TRIM, APPROX-SUBSET-SUM", "approximation; DP",
  "Match a bank deposit to the combination of invoices that adds up to it (payment reconciliation)."),
]


def main():
    root = Path(__file__).resolve().parents[1]
    import json
    for mp in sorted((root / "algorithms").glob("*/meta.json")):
        m = json.loads(mp.read_text())
        if (mp.parent / "video" / f"{m['slug']}.mp4").exists():
            DONE[A[m["id"] - 1][2]] = f"algorithms/{mp.parent.name}"
    rows = []
    for n, (ch, ctitle, name, procs, tags, problem) in enumerate(A, 1):
        rows.append({"id": n, "chapter": ch, "chapter_title": ctitle, "algorithm": name, "procedures": procs,
                     "tags": tags, "real_world_problem": problem,
                     "python": "done" if name in DONE else "planned", "java": "done" if name in DONE else "planned",
                     "video": "done" if name in DONE else "planned", "folder": DONE.get(name, "")})
    with open(root / "catalog" / "algorithms.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    lines = ["| # | Ch. | Algorithm | Tags | Real-world problem | Python | Java | Video |",
             "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        name = f"[{r['algorithm']}]({r['folder']})" if r["folder"] else r["algorithm"]
        mark = lambda s: "✅" if s == "done" else "⏳"
        lines.append(f"| {r['id']} | {r['chapter']} | {name} | {r['tags']} | {r['real_world_problem']} | "
                     f"{mark(r['python'])} | {mark(r['java'])} | {mark(r['video'])} |")
    table = "\n".join(lines)
    done_rows = ["| Algorithm | Real-world problem | Code | Video |", "|---|---|---|---|",
                 "| [Merge sort](algorithms/ch02_merge_sort) (§2.3) | Put a day's bank transactions from three branches into time order | "
                 "[Python](algorithms/ch02_merge_sort/python/merge_sort.py) · [Java](algorithms/ch02_merge_sort/java/MergeSort.java) | "
                 "[MP4](algorithms/ch02_merge_sort/video/merge_sort_bank_transactions.mp4) |"]
    metas = []
    for mp in sorted((root / "algorithms").glob("*/meta.json")):
        m = json.loads(mp.read_text())
        if (mp.parent / "video" / f"{m['slug']}.mp4").exists():
            metas.append((m["id"], mp.parent.name, m))
    for _, fold, m in sorted(metas):
        py = next((mp.parent / "python").glob(f"{m['slug']}.py"), None) if False else None
        done_rows.append(f"| [{m['name']}](algorithms/{fold}) (§{m['section']}) | {m['problem_title']} | "
                         f"[Python](algorithms/{fold}/python/{m['slug']}.py) · [Java](algorithms/{fold}/java/{m['java_class']}.java) | "
                         f"[MP4](algorithms/{fold}/video/{m['slug']}.mp4) |")
    readme = root / "README.md"
    text = readme.read_text()
    start, end = "<!-- CATALOG START -->", "<!-- CATALOG END -->"
    text = text[:text.index(start) + len(start)] + "\n" + table + "\n" + text[text.index(end):]
    ds, de = "<!-- DONE START -->", "<!-- DONE END -->"
    text = text[:text.index(ds) + len(ds)] + "\n" + "\n".join(done_rows) + "\n" + text[text.index(de):]
    readme.write_text(text)
    chapters = sorted({r["chapter"] for r in rows})
    print(f"{len(rows)} algorithms across {len(chapters)} chapters; done: {sum(r['python'] == 'done' for r in rows)}")


if __name__ == "__main__":
    main()
