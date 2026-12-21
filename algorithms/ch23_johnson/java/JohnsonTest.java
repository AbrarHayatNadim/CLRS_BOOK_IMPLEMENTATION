import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java JohnsonTest */
public final class JohnsonTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }
    static final long INF = Johnson.INF;

    static long[][] floydWarshall(int n, List<Johnson.Edge> edges) {
        long[][] d = new long[n][n];
        for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) d[i][j] = i == j ? 0 : INF;
        for (Johnson.Edge e : edges) d[e.u()][e.v()] = Math.min(d[e.u()][e.v()], e.w());
        for (int k = 0; k < n; k++)
            for (int i = 0; i < n; i++)
                for (int j = 0; j < n; j++)
                    if (d[i][k] < INF && d[k][j] < INF && d[i][k] + d[k][j] < d[i][j]) d[i][j] = d[i][k] + d[k][j];
        return d;
    }

    /** Random digraph; shifted weights w + h(u) - h(v) (w >= 0) can be negative but form no negative cycle. */
    static List<Johnson.Edge> randomGraph(Random rng, int n, double p, boolean shifted) {
        long[] h = new long[n];
        for (int i = 0; i < n; i++) h[i] = rng.nextInt(13);
        List<Johnson.Edge> edges = new ArrayList<>();
        for (int u = 0; u < n; u++)
            for (int v = 0; v < n; v++)
                if (u != v && rng.nextDouble() < p) {
                    long w = rng.nextInt(16);
                    edges.add(new Johnson.Edge(u, v, shifted ? w + h[u] - h[v] : w));
                }
        return edges;
    }

    public static void main(String[] args) throws Exception {
        Johnson.Result t = Johnson.johnson(2, List.of(new Johnson.Edge(0, 1, -5)));
        check(Arrays.deepEquals(t.d, new long[][] {{0, -5}, {INF, 0}}), "tiny");
        check(Johnson.route(t.pi, 1, 0) == null, "no route");
        Random rng = new Random(23);
        for (int trial = 0; trial < 150; trial++) {
            int n = 1 + rng.nextInt(8);
            List<Johnson.Edge> edges = randomGraph(rng, n, 0.4, trial % 3 != 0);
            Johnson.Result r = Johnson.johnson(n, edges);
            check(Arrays.deepEquals(r.d, floydWarshall(n, edges)), "vs Floyd-Warshall " + trial);
            for (int s = 0; s < n; s++) check(Arrays.equals(r.d[s], Johnson.bellmanFord(n, edges, s)), "vs Bellman-Ford");
            boolean nonneg = true;
            for (long w : r.reweighted) nonneg &= w >= 0;
            check(nonneg, "reweighted weights >= 0");
            long[][] w = floydWarshall(n, List.of());
            for (Johnson.Edge e : edges) w[e.u()][e.v()] = Math.min(w[e.u()][e.v()], e.w());
            for (int s = 0; s < n; s++)
                for (int x = 0; x < n; x++) {
                    List<Integer> p = Johnson.route(r.pi, s, x);
                    if (r.d[s][x] >= INF) { check(p == null, "unreachable"); continue; }
                    long sum = 0;
                    for (int q = 0; q + 1 < p.size(); q++) sum += w[p.get(q)][p.get(q + 1)];
                    check(sum == r.d[s][x], "route weight");
                }
        }
        Random rng2 = new Random(4);
        for (int trial = 0; trial < 60; trial++) {
            int n = 2 + rng2.nextInt(6);
            List<Johnson.Edge> edges = randomGraph(rng2, n, 0.4, false);
            int a = rng2.nextInt(n), b = (a + 1 + rng2.nextInt(n - 1)) % n;
            edges.add(new Johnson.Edge(a, b, -(6 + rng2.nextInt(4))));
            edges.add(new Johnson.Edge(b, a, 1 + rng2.nextInt(5)));
            boolean thrown = false;
            try { Johnson.johnson(n, edges); } catch (Johnson.NegativeCycleException ex) { thrown = true; }
            check(thrown, "negative cycle detected " + trial);
        }
        Johnson.Graph g = Johnson.load(Path.of("../data/freight_lanes.csv"));
        check(g.names().equals(List.of("PEN", "IPH", "KL", "JB", "KTN")), "hub order");
        Johnson.Result r = Johnson.johnson(5, g.edges());
        check(Arrays.equals(r.h, new long[] {0, -4, -3, 0, 0}), "potentials");
        check(Arrays.deepEquals(r.d, new long[][] {{0, 4, 7, 13, 11}, {INF, 0, 3, 9, 7}, {INF, -1, 0, 6, 6},
                {INF, -4, -3, 0, 3}, {INF, -3, -2, 4, 0}}), "freight matrix");
        List<String> rep = Johnson.report(g);
        check(rep.get(rep.size() - 1).equals("Best rebate route: JB -> KL -> IPH (-4)"), "best rebate route");
        System.out.println("All " + passed + " checks passed.");
    }
}
