import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.PriorityQueue;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java FloydWarshallTest */
public final class FloydWarshallTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }
    static final long INF = FloydWarshall.INF;

    /** Bellman-Ford from s; returns distances, with d[n] = 1 if a negative cycle is reachable. */
    static long[] bellmanFord(int n, List<FloydWarshall.Edge> edges, int s) {
        long[] d = new long[n + 1];
        Arrays.fill(d, INF);
        d[s] = 0; d[n] = 0;
        for (int r = 0; r < n - 1; r++)
            for (FloydWarshall.Edge e : edges)
                if (d[e.u()] < INF && d[e.u()] + e.w() < d[e.v()]) d[e.v()] = d[e.u()] + e.w();
        for (FloydWarshall.Edge e : edges) if (d[e.u()] < INF && d[e.u()] + e.w() < d[e.v()]) d[n] = 1;
        return d;
    }

    static long[] dijkstra(int n, List<FloydWarshall.Edge> edges, int s) {
        long[] d = new long[n];
        Arrays.fill(d, INF);
        d[s] = 0;
        PriorityQueue<long[]> pq = new PriorityQueue<>((a, b) -> a[0] != b[0] ? Long.compare(a[0], b[0]) : Long.compare(a[1], b[1]));
        pq.add(new long[] {0, s});
        while (!pq.isEmpty()) {
            long[] top = pq.poll();
            int u = (int) top[1];
            if (top[0] > d[u]) continue;
            for (FloydWarshall.Edge e : edges)
                if (e.u() == u && d[u] + e.w() < d[e.v()]) { d[e.v()] = d[u] + e.w(); pq.add(new long[] {d[e.v()], e.v()}); }
        }
        return d;
    }

    static List<FloydWarshall.Edge> randomGraph(Random rng, int n, double p, boolean negative) {
        long[] h = new long[n];
        for (int i = 0; i < n; i++) h[i] = rng.nextInt(11);
        List<FloydWarshall.Edge> edges = new ArrayList<>();
        for (int u = 0; u < n; u++)
            for (int v = 0; v < n; v++)
                if (u != v && rng.nextDouble() < p) {
                    long w = 1 + rng.nextInt(20);
                    edges.add(new FloydWarshall.Edge(u, v, negative ? w + h[u] - h[v] : w));
                }
        return edges;
    }

    static List<String> names(int n) { List<String> l = new ArrayList<>(); for (int i = 0; i < n; i++) l.add("v" + i); return l; }

    public static void main(String[] args) throws Exception {
        Random rng = new Random(11);
        for (int trial = 0; trial < 120; trial++) {
            int n = 1 + rng.nextInt(8);
            boolean neg = trial % 2 == 1;
            List<FloydWarshall.Edge> edges = randomGraph(rng, n, 0.4, neg);
            long[][] w = new FloydWarshall.Graph(names(n), edges).weightMatrix();
            FloydWarshall.Result r = FloydWarshall.run(w);
            check(!FloydWarshall.hasNegativeCycle(r.d), "no negative cycle " + trial);
            for (int s = 0; s < n; s++) {
                long[] ref = neg ? Arrays.copyOf(bellmanFord(n, edges, s), n) : dijkstra(n, edges, s);
                check(Arrays.equals(r.d[s], ref), "row " + s + " trial " + trial);
                for (int t = 0; t < n; t++) {
                    List<Integer> p = FloydWarshall.path(r.pi, s, t);
                    if (r.d[s][t] >= INF) { check(p == null, "no path"); continue; }
                    long sum = 0;
                    for (int q = 0; q + 1 < p.size(); q++) sum += w[p.get(q)][p.get(q + 1)];
                    check(sum == r.d[s][t] && p.get(0) == s && p.get(p.size() - 1) == t, "path weight");
                }
            }
        }
        Random rng2 = new Random(5);
        for (int trial = 0; trial < 100; trial++) {
            int n = 2 + rng2.nextInt(6);
            List<FloydWarshall.Edge> edges = randomGraph(rng2, n, 0.4, false);
            if (trial % 2 == 0) {
                int a = rng2.nextInt(n), b = (a + 1 + rng2.nextInt(n - 1)) % n;
                edges.add(new FloydWarshall.Edge(a, b, -(5 + rng2.nextInt(5))));
                edges.add(new FloydWarshall.Edge(b, a, 1 + rng2.nextInt(4)));
            }
            boolean expect = false;
            for (int s = 0; s < n; s++) expect |= bellmanFord(n, edges, s)[n] == 1;
            FloydWarshall.Result r = FloydWarshall.run(new FloydWarshall.Graph(names(n), edges).weightMatrix());
            check(FloydWarshall.hasNegativeCycle(r.d) == expect, "negative cycle " + trial);
            if (trial % 2 == 0) check(expect, "planted cycle found");
        }
        FloydWarshall.Graph g = FloydWarshall.load(Path.of("../data/warehouse_routes.csv"));
        FloydWarshall.Result r = FloydWarshall.run(g.weightMatrix());
        long[][] expect = { {0, 30, 70, 95, 115}, {35, 0, 40, 65, 85}, {80, 45, 0, 25, 45}, {100, 95, 50, 0, 20}, {80, 75, 30, 55, 0} };
        check(Arrays.deepEquals(r.d, expect), "warehouse matrix");
        check(Arrays.equals(r.updates, new int[] {2, 5, 4, 3, 3}), "updates per round");
        check(FloydWarshall.path(r.pi, 0, 4).equals(List.of(0, 1, 2, 3, 4)), "PKG -> KLIA route");
        check(FloydWarshall.report(g).get(FloydWarshall.report(g).size() - 2)
                .equals("Route PKG -> KLIA: PKG -> SA -> BGI -> NLI -> KLIA (115 min)"), "route line");
        System.out.println("All " + passed + " checks passed.");
    }
}
