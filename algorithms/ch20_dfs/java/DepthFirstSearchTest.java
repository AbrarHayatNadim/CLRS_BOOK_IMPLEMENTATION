import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java DepthFirstSearchTest */
public final class DepthFirstSearchTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    /** Reference: transitive closure by Warshall (paths of at least one edge). */
    static boolean[][] reach(List<List<Integer>> adj) {
        int n = adj.size();
        boolean[][] r = new boolean[n][n];
        for (int u = 0; u < n; u++) for (int v : adj.get(u)) r[u][v] = true;
        for (int k = 0; k < n; k++) for (int i = 0; i < n; i++) if (r[i][k]) for (int j = 0; j < n; j++) if (r[k][j]) r[i][j] = true;
        return r;
    }

    public static void main(String[] args) throws Exception {
        DepthFirstSearch.Result one = DepthFirstSearch.dfs(List.of(new ArrayList<>()));
        check(one.d[0] == 1 && one.f[0] == 2, "single vertex");
        DepthFirstSearch.Result loop = DepthFirstSearch.dfs(List.of(List.of(0)));
        check(loop.edges.get(0).kind().equals(DepthFirstSearch.BACK), "self-loop is a back edge");

        Random rng = new Random(11);
        for (int trial = 0; trial < 300; trial++) {
            int n = 1 + rng.nextInt(10);
            double p = rng.nextDouble() * 0.4;
            List<List<Integer>> adj = new ArrayList<>();
            int m = 0;
            for (int u = 0; u < n; u++) {
                List<Integer> l = new ArrayList<>();
                for (int v = 0; v < n; v++) if (rng.nextDouble() < p) { l.add(v); m++; }
                adj.add(l);
            }
            DepthFirstSearch.Result r = DepthFirstSearch.dfs(adj);
            int[] all = new int[2 * n];
            for (int v = 0; v < n; v++) { all[2 * v] = r.d[v]; all[2 * v + 1] = r.f[v]; }
            Arrays.sort(all);
            boolean ok = r.edges.size() == m;
            for (int k = 0; k < 2 * n; k++) ok &= all[k] == k + 1;
            for (int u = 0; u < n; u++)
                for (int v = 0; v < n; v++)
                    if (u != v) {
                        boolean disjoint = r.f[u] < r.d[v] || r.f[v] < r.d[u];
                        boolean nested = (r.d[u] < r.d[v] && r.f[v] < r.f[u]) || (r.d[v] < r.d[u] && r.f[u] < r.f[v]);
                        ok &= disjoint || nested;
                    }
            boolean back = false;
            for (DepthFirstSearch.Edge e : r.edges) {
                int u = e.u(), v = e.v();
                switch (e.kind()) {
                    case "tree" -> ok &= r.pi[v] == u && r.d[u] < r.d[v] && r.f[v] < r.f[u];
                    case "forward" -> ok &= r.d[u] < r.d[v] && r.f[v] < r.f[u];
                    case "back" -> { ok &= r.d[v] <= r.d[u] && r.f[u] <= r.f[v]; back = true; }
                    default -> ok &= r.f[v] < r.d[u];
                }
            }
            boolean[][] R = reach(adj);
            boolean cyc = false;
            for (int u = 0; u < n; u++) cyc |= R[u][u];
            ok &= cyc == back;
            for (List<Integer> c : DepthFirstSearch.cycles(r)) {
                ok &= c.get(0).equals(c.get(c.size() - 1));
                for (int k = 0; k + 1 < c.size(); k++) ok &= adj.get(c.get(k)).contains(c.get(k + 1));
            }
            check(ok, "random graph " + trial);
        }

        DepthFirstSearch.Digraph g = DepthFirstSearch.load(Path.of("../data/imports.csv"));
        DepthFirstSearch.Result r = DepthFirstSearch.dfs(g.adj);
        check(Arrays.equals(r.d, new int[] { 1, 2, 14, 9, 3, 4, 10, 5, 17 }), "imports discovery times");
        check(Arrays.equals(r.f, new int[] { 16, 13, 15, 12, 8, 7, 11, 6, 18 }), "imports finish times");
        List<String> cyc = new ArrayList<>();
        for (List<Integer> c : DepthFirstSearch.cycles(r)) {
            List<String> names = new ArrayList<>();
            for (int x : c) names.add(g.names.get(x));
            cyc.add(String.join(">", names));
        }
        check(cyc.equals(List.of("auth>utils>config>auth", "db>models>db")), "imports cycles");
        System.out.println("All " + passed + " checks passed.");
    }
}
