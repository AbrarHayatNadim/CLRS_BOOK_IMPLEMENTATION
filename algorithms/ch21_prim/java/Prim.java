import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

/**
 * Prim's minimum-spanning-tree algorithm (CLRS 4th ed., Section 21.2) with a binary min-heap
 * supporting DECREASE-KEY: plan power lines from the Seremban substation to 8 towns in
 * Negeri Sembilan with the least total line length.
 *
 * Tie-break (same as the Python version): the heap orders by (key, vertex index); vertices are
 * numbered by first appearance in the file and adjacency lists are in file order.
 * key = Integer.MAX_VALUE stands for infinity, pi = -1 for NIL.
 *
 * Run: javac Prim.java && java Prim ../data/power_lines.csv
 */
public final class Prim {
    public static final int INF = Integer.MAX_VALUE;

    /** Binary min-heap of vertices ordered by (key[v], v), with pos[v] for DECREASE-KEY. */
    public static final class MinHeap {
        private final int[] key, a, pos;
        private int size = 0;

        public MinHeap(int[] key) {
            this.key = key;
            a = new int[key.length];
            pos = new int[key.length];
            Arrays.fill(pos, -1);
        }

        private boolean less(int i, int j) {
            int x = a[i], y = a[j];
            return key[x] != key[y] ? key[x] < key[y] : x < y;
        }

        private void swap(int i, int j) {
            int t = a[i]; a[i] = a[j]; a[j] = t;
            pos[a[i]] = i;
            pos[a[j]] = j;
        }

        private void up(int i) {
            while (i > 0 && less(i, (i - 1) / 2)) { swap(i, (i - 1) / 2); i = (i - 1) / 2; }
        }

        private void down(int i) {                      // MIN-HEAPIFY
            while (true) {
                int l = 2 * i + 1, r = 2 * i + 2, m = i;
                if (l < size && less(l, m)) m = l;
                if (r < size && less(r, m)) m = r;
                if (m == i) return;
                swap(i, m);
                i = m;
            }
        }

        public void insert(int v) { a[size] = v; pos[v] = size; up(size++); }

        public int extractMin() {
            int top = a[0];
            swap(0, --size);
            pos[top] = -1;
            if (size > 0) down(0);
            return top;
        }

        public void decreaseKey(int v, int k) { key[v] = k; up(pos[v]); }

        public boolean contains(int v) { return pos[v] != -1; }

        public boolean isEmpty() { return size == 0; }
    }

    public static final class Graph {
        public final List<String> names = new ArrayList<>();
        public final List<List<int[]>> adj = new ArrayList<>();      // adj[u] = {v, w} pairs in file order

        int vertex(String name) {
            int i = names.indexOf(name);
            if (i >= 0) return i;
            names.add(name);
            adj.add(new ArrayList<>());
            return names.size() - 1;
        }

        void addEdge(String a, String b, int w) {
            int u = vertex(a), v = vertex(b);
            adj.get(u).add(new int[] { v, w });
            adj.get(v).add(new int[] { u, w });
        }
    }

    public static final class Result {
        public final List<Integer> order = new ArrayList<>();
        public final int[] key, pi;
        Result(int n) { key = new int[n]; pi = new int[n]; }
    }

    private Prim() { }

    /** CLRS MST-PRIM(G, w, r). */
    public static Result mst(List<List<int[]>> adj, int r) {
        int n = adj.size();
        Result res = new Result(n);
        Arrays.fill(res.key, INF);
        Arrays.fill(res.pi, -1);
        res.key[r] = 0;
        MinHeap q = new MinHeap(res.key);
        for (int u = 0; u < n; u++) q.insert(u);
        while (!q.isEmpty()) {
            int u = q.extractMin();                         // EXTRACT-MIN(Q)
            res.order.add(u);
            for (int[] e : adj.get(u)) {
                int v = e[0], w = e[1];
                if (q.contains(v) && w < res.key[v]) {      // a lighter edge into v
                    res.pi[v] = u;
                    q.decreaseKey(v, w);                    // DECREASE-KEY(Q, v, w(u, v))
                }
            }
        }
        return res;
    }

    static Graph load(Path csv) throws IOException {
        Graph g = new Graph();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",");
            g.addEdge(f[0], f[1], Integer.parseInt(f[2].trim()));
        }
        return g;
    }

    public static void main(String[] args) throws IOException {
        Graph g = load(Path.of(args.length > 0 ? args[0] : "../data/power_lines.csv"));
        Result r = mst(g.adj, g.names.indexOf("SBN"));
        List<String> parts = new ArrayList<>();
        int total = 0;
        for (int v : r.order) {
            if (r.pi[v] == -1) continue;
            parts.add(g.names.get(r.pi[v]) + "-" + g.names.get(v) + " " + r.key[v]);
            total += r.key[v];
        }
        System.out.println("Power lines: " + String.join(", ", parts));
        System.out.println("Total: " + total + " km, " + parts.size() + " lines");
    }
}
