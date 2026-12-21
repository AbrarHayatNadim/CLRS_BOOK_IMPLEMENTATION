import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java ApspRepeatedSquaringTest */
public final class ApspRepeatedSquaringTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }
    static final long INF = ApspRepeatedSquaring.INF;

    static long[][] bellmanFordAll(int n, List<ApspRepeatedSquaring.Edge> edges) {
        long[][] out = new long[n][n];
        for (int s = 0; s < n; s++) {
            long[] d = out[s];
            Arrays.fill(d, INF);
            d[s] = 0;
            for (int r = 0; r < n - 1; r++)
                for (ApspRepeatedSquaring.Edge e : edges)
                    if (d[e.u()] < INF && d[e.u()] + e.w() < d[e.v()]) d[e.v()] = d[e.u()] + e.w();
        }
        return out;
    }

    public static void main(String[] args) throws Exception {
        Random rng = new Random(7);
        for (int trial = 0; trial < 80; trial++) {
            int n = 1 + rng.nextInt(8);
            long[] h = new long[n];
            for (int i = 0; i < n; i++) h[i] = rng.nextInt(11);
            List<ApspRepeatedSquaring.Edge> edges = new ArrayList<>();
            List<String> names = new ArrayList<>();
            for (int i = 0; i < n; i++) names.add("v" + i);
            for (int u = 0; u < n; u++)
                for (int v = 0; v < n; v++)
                    if (u != v && rng.nextDouble() < 0.4) {
                        long w = 1 + rng.nextInt(20);
                        edges.add(new ApspRepeatedSquaring.Edge(u, v, trial % 2 == 1 ? w + h[u] - h[v] : w));  // no negative cycle
                    }
            long[][] w = new ApspRepeatedSquaring.Graph(names, edges).weightMatrix();
            long[][] ref = bellmanFordAll(n, edges);
            check(Arrays.deepEquals(ApspRepeatedSquaring.slowApsp(w, null), ref), "slow vs Bellman-Ford " + trial);
            check(Arrays.deepEquals(ApspRepeatedSquaring.fasterApsp(w, null), ref), "faster vs Bellman-Ford " + trial);
        }
        for (int n = 2; n < 10; n++) {
            long[][] w = new long[n][n];
            ApspRepeatedSquaring.Stats s1 = new ApspRepeatedSquaring.Stats(), s2 = new ApspRepeatedSquaring.Stats();
            ApspRepeatedSquaring.slowApsp(w, s1);
            ApspRepeatedSquaring.fasterApsp(w, s2);
            check(s1.products == n - 2 && s2.products == 32 - Integer.numberOfLeadingZeros(n - 2), "product counts n=" + n);
        }
        ApspRepeatedSquaring.Graph g = ApspRepeatedSquaring.load(Path.of("../data/travel_minutes.csv"));
        check(g.names().equals(List.of("KL", "PJ", "SA", "KLG", "PTJ")), "town order");
        ApspRepeatedSquaring.Stats s1 = new ApspRepeatedSquaring.Stats(), s2 = new ApspRepeatedSquaring.Stats();
        long[][] slow = ApspRepeatedSquaring.slowApsp(g.weightMatrix(), s1);
        long[][] fast = ApspRepeatedSquaring.fasterApsp(g.weightMatrix(), s2);
        long[][] expect = { {0, 20, 38, 53, 35}, {25, 0, 18, 33, 60}, {47, 22, 0, 15, 82}, {64, 39, 17, 0, 99}, {38, 52, 30, 45, 0} };
        check(Arrays.deepEquals(fast, expect), "travel table");
        check(Arrays.deepEquals(slow, expect), "slow travel table");
        check(s1.products == 3 && s1.steps == 375 && s2.products == 2 && s2.steps == 250, "travel counts");
        System.out.println("All " + passed + " checks passed.");
    }
}
