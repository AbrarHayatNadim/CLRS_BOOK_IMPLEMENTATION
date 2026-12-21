import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java StronglyConnectedComponentsTest */
public final class StronglyConnectedComponentsTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    /** Reference: reflexive-transitive closure by Warshall. */
    static boolean[][] reach(List<List<Integer>> adj) {
        int n = adj.size();
        boolean[][] r = new boolean[n][n];
        for (int u = 0; u < n; u++) { r[u][u] = true; for (int v : adj.get(u)) r[u][v] = true; }
        for (int k = 0; k < n; k++) for (int i = 0; i < n; i++) if (r[i][k]) for (int j = 0; j < n; j++) if (r[k][j]) r[i][j] = true;
        return r;
    }

    public static void main(String[] args) throws Exception {
        check(StronglyConnectedComponents.scc(new ArrayList<>()).components.isEmpty(), "empty");
        check(StronglyConnectedComponents.scc(List.of(List.of(0))).components.equals(List.of(List.of(0))), "self-loop");
        check(StronglyConnectedComponents.scc(List.of(List.of(1), List.of())).components.equals(List.of(List.of(0), List.of(1))), "one edge");
        check(StronglyConnectedComponents.scc(List.of(List.of(1), List.of(0))).components.equals(List.of(List.of(0, 1))), "two-cycle");

        Random rng = new Random(3);
        double[] ps = { 0.1, 0.2, 0.35 };
        for (int trial = 0; trial < 300; trial++) {
            int n = 1 + rng.nextInt(12);
            List<List<Integer>> adj = new ArrayList<>();
            for (int u = 0; u < n; u++) {
                double p = ps[rng.nextInt(3)];
                List<Integer> l = new ArrayList<>();
                for (int v = 0; v < n; v++) if (rng.nextDouble() < p) l.add(v);
                adj.add(l);
            }
            List<List<Integer>> comps = StronglyConnectedComponents.scc(adj).components;
            int[] which = new int[n];
            Arrays.fill(which, -1);
            boolean ok = true;
            for (int k = 0; k < comps.size(); k++) for (int v : comps.get(k)) { ok &= which[v] == -1; which[v] = k; }
            for (int v = 0; v < n; v++) ok &= which[v] != -1;
            boolean[][] r = reach(adj);
            for (int u = 0; u < n; u++) for (int v = 0; v < n; v++) ok &= (which[u] == which[v]) == (r[u][v] && r[v][u]);
            for (int u = 0; u < n; u++) for (int v : adj.get(u)) ok &= which[u] <= which[v];   // topological order of G^SCC
            check(ok, "random graph " + trial);
        }

        StronglyConnectedComponents.Digraph g = StronglyConnectedComponents.load(Path.of("../data/payments.csv"));
        StronglyConnectedComponents.Result r = StronglyConnectedComponents.scc(g.adj);
        List<String> comps = new ArrayList<>();
        for (List<Integer> c : r.components) {
            StringBuilder sb = new StringBuilder();
            for (int v : c) sb.append(g.names.get(v));
            comps.add(sb.toString());
        }
        check(comps.equals(List.of("ACB", "DFE", "GH", "I")), "payment components");
        check(Arrays.equals(r.f, new int[] { 12, 11, 10, 9, 8, 7, 18, 17, 16 }), "finish times");
        long[] flows = new long[r.components.size()];
        for (int k = 0; k < flows.length; k++) flows[k] = StronglyConnectedComponents.internalFlow(g, r.components.get(k));
        check(Arrays.equals(flows, new long[] { 142500, 87500, 17800, 0 }), "cycled amounts");
        System.out.println("All " + passed + " checks passed.");
    }
}
