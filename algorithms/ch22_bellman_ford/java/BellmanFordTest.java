import java.math.BigDecimal;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashSet;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java BellmanFordTest */
public final class BellmanFordTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    static final long INF = BellmanFord.INF;

    static long add(long a, long b) { return a == INF || b == INF ? INF : a + b; }

    static long[][] floydWarshall(int n, List<BellmanFord.Edge> edges) {
        long[][] D = new long[n][n];
        for (int i = 0; i < n; i++) { Arrays.fill(D[i], INF); D[i][i] = 0; }
        for (BellmanFord.Edge e : edges) D[e.u()][e.v()] = Math.min(D[e.u()][e.v()], e.w());
        for (int k = 0; k < n; k++)
            for (int i = 0; i < n; i++)
                for (int j = 0; j < n; j++)
                    if (add(D[i][k], D[k][j]) < D[i][j]) D[i][j] = add(D[i][k], D[k][j]);
        return D;
    }

    public static void main(String[] args) throws Exception {
        // unreachable vertices and an unreachable negative cycle
        List<BellmanFord.Edge> g = List.of(new BellmanFord.Edge(0, 1, 2), new BellmanFord.Edge(2, 3, -5),
                new BellmanFord.Edge(3, 2, 1));
        BellmanFord.Result r = BellmanFord.bellmanFord(4, g, 0);
        check(r.ok(), "unreachable negative cycle ignored");
        check(Arrays.equals(r.d(), new long[] { 0, 2, INF, INF }), "unreachable d = INF");
        check(r.pi()[2] == -1 && r.pi()[3] == -1, "unreachable pi = NIL");
        // negative edges, no cycle
        r = BellmanFord.bellmanFord(4, List.of(new BellmanFord.Edge(0, 1, 4), new BellmanFord.Edge(0, 2, 5),
                new BellmanFord.Edge(2, 1, -3), new BellmanFord.Edge(1, 3, 2)), 0);
        check(r.ok() && Arrays.equals(r.d(), new long[] { 0, 2, 5, 4 }), "negative edges");
        // seeded random graphs against Floyd-Warshall
        Random rng = new Random(22);
        for (int t = 0; t < 400; t++) {
            int n = 1 + rng.nextInt(7), m = rng.nextInt(15), s = rng.nextInt(n);
            List<BellmanFord.Edge> e = new ArrayList<>();
            for (int i = 0; i < m; i++) e.add(new BellmanFord.Edge(rng.nextInt(n), rng.nextInt(n), rng.nextInt(14) - 4));
            long[][] D = floydWarshall(n, e);
            boolean neg = false;
            for (int v = 0; v < n; v++) neg |= D[s][v] != INF && D[v][v] < 0;
            r = BellmanFord.bellmanFord(n, e, s);
            check(r.ok() == !neg, "random detect " + t);
            if (r.ok()) check(Arrays.equals(r.d(), D[s]), "random d " + t);
            else {
                List<Integer> c = BellmanFord.findNegativeCycle(n, e, r.d(), r.pi());
                check(c != null && new HashSet<>(c).size() == c.size() && BellmanFord.cycleWeight(e, c) < 0, "random cycle " + t);
            }
        }
        check(BellmanFord.weight("1") == 0 && BellmanFord.weight("0.2240") == 1496109, "weights");
        check(BellmanFord.fmt(-1205971).equals("-1.2060") && BellmanFord.fmt(-49).equals("0.0000"), "fmt");
        // the real data
        BellmanFord.Market mk = BellmanFord.load(Path.of("../data/fx_quotes.csv"));
        check(mk.names.equals(List.of("MYR", "USD", "SGD", "EUR", "GBP", "JPY")), "currencies");
        check(mk.edges.stream().map(BellmanFord.Edge::w).toList().equals(List.of(1496109L, -1492904L, 1208985L,
                -1205971L, -292670L, 83382L, -1574846L, 156654L, -1731656L, -4718499L, 3519981L)), "fx weights");
        r = BellmanFord.bellmanFord(mk.names.size(), mk.edges, 0);
        check(!r.ok(), "fx arbitrage detected");
        List<Integer> c = BellmanFord.findNegativeCycle(mk.names.size(), mk.edges, r.d(), r.pi());
        check(c.equals(List.of(0, 1, 2)), "fx loop MYR USD SGD");
        check(BellmanFord.cycleWeight(mk.edges, c) == -2532, "fx loop weight");
        check(BellmanFord.loopProduct(mk, c).compareTo(new BigDecimal("1.0025344")) == 0, "fx product");
        System.out.println("All " + passed + " checks passed.");
    }
}
