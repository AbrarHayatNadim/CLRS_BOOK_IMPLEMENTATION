import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java DijkstraTest */
public final class DijkstraTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    static final long INF = Dijkstra.INF;

    static long add(long a, long b) { return a == INF || b == INF ? INF : a + b; }

    static long[][] floydWarshall(List<List<Dijkstra.Arc>> adj) {
        int n = adj.size();
        long[][] D = new long[n][n];
        for (int i = 0; i < n; i++) { Arrays.fill(D[i], INF); D[i][i] = 0; }
        for (int u = 0; u < n; u++) for (Dijkstra.Arc a : adj.get(u)) D[u][a.v()] = Math.min(D[u][a.v()], a.w());
        for (int k = 0; k < n; k++)
            for (int i = 0; i < n; i++)
                for (int j = 0; j < n; j++)
                    if (add(D[i][k], D[k][j]) < D[i][j]) D[i][j] = add(D[i][k], D[k][j]);
        return D;
    }

    public static void main(String[] args) throws Exception {
        Dijkstra.Result r = Dijkstra.dijkstra(List.of(List.of()), 0);
        check(r.d()[0] == 0 && r.order().equals(List.of(0)), "single vertex");
        r = Dijkstra.dijkstra(List.of(List.of(new Dijkstra.Arc(1, 4)), List.of(), List.of(new Dijkstra.Arc(0, 1))), 0);
        check(Arrays.equals(r.d(), new long[] { 0, 4, INF }) && r.pi()[2] == -1, "unreachable");
        boolean threw = false;
        try { Dijkstra.dijkstra(List.of(List.of(new Dijkstra.Arc(1, -1)), List.of()), 0); }
        catch (IllegalArgumentException e) { threw = true; }
        check(threw, "negative weight rejected");
        Random rng = new Random(22);
        for (int t = 0; t < 400; t++) {
            int n = 1 + rng.nextInt(8), m = rng.nextInt(21), s = rng.nextInt(n);
            List<List<Dijkstra.Arc>> adj = new ArrayList<>();
            for (int i = 0; i < n; i++) adj.add(new ArrayList<>());
            for (int i = 0; i < m; i++) adj.get(rng.nextInt(n)).add(new Dijkstra.Arc(rng.nextInt(n), rng.nextInt(13)));
            r = Dijkstra.dijkstra(adj, s);
            check(Arrays.equals(r.d(), floydWarshall(adj)[s]), "random " + t);
            boolean sorted = true;
            for (int k = 1; k < r.order().size(); k++) sorted &= r.d()[r.order().get(k - 1)] <= r.d()[r.order().get(k)];
            check(sorted, "settled in non-decreasing d " + t);
        }
        Dijkstra.RoadMap g = Dijkstra.load(Path.of("../data/roads.csv"));
        r = Dijkstra.dijkstra(g.adj, g.names.indexOf("SA"));
        check(r.order().stream().map(g.names::get).toList().equals(List.of("SA", "SJ", "PC", "PJ", "BS", "KLC", "CH")), "settled order");
        check(Arrays.equals(r.d(), new long[] { 0, 12, 20, 22, 31, 39, 51 }), "minutes");
        check(Dijkstra.pathTo(r.pi(), g.names.indexOf("CH")).stream().map(g.names::get).toList()
                .equals(List.of("SA", "SJ", "PJ", "BS", "KLC", "CH")), "route to CH");
        System.out.println("All " + passed + " checks passed.");
    }
}
