import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;

/**
 * Dijkstra's algorithm (CLRS 4th ed., Section 22.3) with a binary min-heap supporting DECREASE-KEY:
 * the fastest delivery routes from a parcel hub in Shah Alam to drop-off areas in the Klang Valley.
 * O((V + E) lg V); all weights must be non-negative.
 *
 * Shared conventions with the Python version: the heap orders by (d, vertex number); vertices are
 * numbered by first appearance in the file; each two-way road adds v to Adj[u] then u to Adj[v].
 * d = Long.MAX_VALUE stands for infinity, pi = -1 for NIL.
 *
 * Run: javac Dijkstra.java && java Dijkstra ../data/roads.csv
 */
public final class Dijkstra {
    public static final long INF = Long.MAX_VALUE;

    /** Edge to v with weight w. */
    public record Arc(int v, long w) { }

    /** Settled order, distances and predecessors. */
    public record Result(List<Integer> order, long[] d, int[] pi) { }

    /** Binary min-heap of vertices ordered by (d[v], v), with pos[v] for DECREASE-KEY. */
    static final class MinHeap {
        private final long[] d;
        private final int[] a, pos;
        private int size = 0;

        MinHeap(long[] d) {
            this.d = d;
            a = new int[d.length];
            pos = new int[d.length];
            Arrays.fill(pos, -1);
        }

        private boolean less(int i, int j) {
            int x = a[i], y = a[j];
            return d[x] != d[y] ? d[x] < d[y] : x < y;
        }

        private void swap(int i, int j) {
            int t = a[i]; a[i] = a[j]; a[j] = t;
            pos[a[i]] = i;
            pos[a[j]] = j;
        }

        private void up(int i) {
            while (i > 0 && less(i, (i - 1) / 2)) { swap(i, (i - 1) / 2); i = (i - 1) / 2; }
        }

        private void down(int i) {                       // MIN-HEAPIFY
            while (true) {
                int l = 2 * i + 1, r = 2 * i + 2, m = i;
                if (l < size && less(l, m)) m = l;
                if (r < size && less(r, m)) m = r;
                if (m == i) return;
                swap(i, m);
                i = m;
            }
        }

        void insert(int v) { a[size] = v; pos[v] = size; up(size++); }

        int extractMin() {
            int top = a[0];
            swap(0, --size);
            pos[top] = -1;
            if (size > 0) down(0);
            return top;
        }

        void decreaseKey(int v) { up(pos[v]); }          // d[v] already lowered

        boolean isEmpty() { return size == 0; }
    }

    private Dijkstra() { }

    /** CLRS: RELAX(u, v, w). */
    static boolean relax(int u, int v, long w, long[] d, int[] pi) {
        if (d[u] != INF && d[u] + w < d[v]) {
            d[v] = d[u] + w;
            pi[v] = u;
            return true;
        }
        return false;
    }

    /** CLRS DIJKSTRA(G, w, s). */
    public static Result dijkstra(List<List<Arc>> adj, int s) {
        int n = adj.size();
        for (List<Arc> out : adj)
            for (Arc a : out) if (a.w() < 0) throw new IllegalArgumentException("Dijkstra needs non-negative edge weights");
        long[] d = new long[n];
        int[] pi = new int[n];
        Arrays.fill(d, INF);                             // INITIALIZE-SINGLE-SOURCE
        Arrays.fill(pi, -1);
        d[s] = 0;
        MinHeap q = new MinHeap(d);
        for (int u = 0; u < n; u++) q.insert(u);
        List<Integer> order = new ArrayList<>();         // the set S
        while (!q.isEmpty()) {
            int u = q.extractMin();                      // EXTRACT-MIN
            order.add(u);
            for (Arc a : adj.get(u))
                if (relax(u, a.v(), a.w(), d, pi)) q.decreaseKey(a.v());   // DECREASE-KEY
        }
        return new Result(order, d, pi);
    }

    public static List<Integer> pathTo(int[] pi, int v) {
        List<Integer> p = new ArrayList<>();
        for (; v != -1; v = pi[v]) p.add(v);
        Collections.reverse(p);
        return p;
    }

    // ------------------------------------------------------------- real problem
    /** Place names and two-way roads as adjacency lists. */
    public static final class RoadMap {
        public final List<String> names = new ArrayList<>();
        public final List<List<Arc>> adj = new ArrayList<>();

        int vertex(String name) {
            if (!names.contains(name)) { names.add(name); adj.add(new ArrayList<>()); }
            return names.indexOf(name);
        }
    }

    static RoadMap load(Path csv) throws IOException {
        RoadMap g = new RoadMap();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",");
            int u = g.vertex(f[0].trim()), v = g.vertex(f[1].trim());
            long m = Long.parseLong(f[2].trim());
            g.adj.get(u).add(new Arc(v, m));             // two-way road
            g.adj.get(v).add(new Arc(u, m));
        }
        return g;
    }

    public static void main(String[] args) throws IOException {
        RoadMap g = load(Path.of(args.length > 0 ? args[0] : "../data/roads.csv"));
        Result r = dijkstra(g.adj, g.names.indexOf("SA"));
        int n = g.names.size(), arcs = 0;
        for (List<Arc> out : g.adj) arcs += out.size();
        System.out.println("Hub: SA, places: " + n + ", two-way roads: " + arcs / 2);
        StringBuilder sb = new StringBuilder();
        for (int u : r.order()) sb.append(sb.length() > 0 ? " " : "").append(g.names.get(u));
        System.out.println("Settled order: " + sb);
        sb = new StringBuilder();
        for (int v = 0; v < n; v++)
            sb.append(v > 0 ? ", " : "").append(g.names.get(v)).append(' ').append(r.d()[v] == INF ? "inf" : r.d()[v]);
        System.out.println("Fastest minutes from SA: " + sb);
        List<Integer> route = pathTo(r.pi(), g.names.indexOf("CH"));
        sb = new StringBuilder();
        for (int v : route) sb.append(sb.length() > 0 ? " -> " : "").append(g.names.get(v));
        System.out.println("Route to CH: " + sb + " (" + r.d()[route.get(route.size() - 1)] + " min)");
    }
}
