import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java BreadthFirstSearchTest */
public final class BreadthFirstSearchTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    /** Reference distances: unit-weight relaxation until nothing changes. */
    static int[] brute(List<List<Integer>> adj, int s) {
        int n = adj.size(), inf = Integer.MAX_VALUE;
        int[] d = new int[n];
        Arrays.fill(d, inf);
        d[s] = 0;
        boolean changed = true;
        while (changed) {
            changed = false;
            for (int u = 0; u < n; u++)
                for (int v : adj.get(u))
                    if (d[u] != inf && d[u] + 1 < d[v]) { d[v] = d[u] + 1; changed = true; }
        }
        for (int v = 0; v < n; v++) if (d[v] == inf) d[v] = -1;
        return d;
    }

    public static void main(String[] args) throws Exception {
        BreadthFirstSearch.Result one = BreadthFirstSearch.bfs(List.of(new ArrayList<>()), 0);
        check(one.d[0] == 0 && one.pi[0] == -1, "single vertex");
        List<List<Integer>> g3 = List.of(List.of(1), List.of(0), List.of());
        BreadthFirstSearch.Result r3 = BreadthFirstSearch.bfs(g3, 0);
        check(r3.d[2] == -1 && BreadthFirstSearch.printPath(r3.pi, 0, 2) == null, "unreachable");

        Random rng = new Random(7);
        for (int trial = 0; trial < 300; trial++) {
            int n = 1 + rng.nextInt(12);
            double p = rng.nextDouble() * 0.5;
            boolean directed = trial % 2 == 0;
            List<List<Integer>> adj = new ArrayList<>();
            for (int i = 0; i < n; i++) adj.add(new ArrayList<>());
            for (int u = 0; u < n; u++)
                for (int v = 0; v < n; v++)
                    if (u != v && (directed || u < v) && rng.nextDouble() < p) {
                        adj.get(u).add(v);
                        if (!directed) adj.get(v).add(u);
                    }
            int s = rng.nextInt(n);
            BreadthFirstSearch.Result r = BreadthFirstSearch.bfs(adj, s);
            check(Arrays.equals(r.d, brute(adj, s)), "random distances " + trial);
            for (int v = 0; v < n; v++) {
                List<Integer> path = BreadthFirstSearch.printPath(r.pi, s, v);
                boolean ok = r.d[v] == -1 ? path == null : path.size() - 1 == r.d[v] && path.get(0) == s && path.get(path.size() - 1) == v;
                for (int k = 0; ok && path != null && k + 1 < path.size(); k++) ok = adj.get(path.get(k)).contains(path.get(k + 1));
                if (!ok) check(false, "path " + trial + " to " + v);
            }
        }

        BreadthFirstSearch.Graph g = BreadthFirstSearch.load(Path.of("../data/kl_rail.csv"));
        int s = g.names.indexOf("SEN");
        BreadthFirstSearch.Result r = BreadthFirstSearch.bfs(g.adj, s);
        check(Arrays.equals(r.d, new int[] { 0, 1, 1, 2, 2, 3, 3, 2, 3 }), "kl rail hops");
        check(g.names.equals(List.of("SEN", "PSN", "HT", "MJ", "BB", "TTW", "KLCC", "CSL", "TRX")), "vertex order");
        List<String> route = new ArrayList<>();
        for (int x : BreadthFirstSearch.printPath(r.pi, s, g.names.indexOf("TRX"))) route.add(g.names.get(x));
        check(route.equals(List.of("SEN", "PSN", "BB", "TRX")), "route to TRX");
        System.out.println("All " + passed + " checks passed.");
    }
}
