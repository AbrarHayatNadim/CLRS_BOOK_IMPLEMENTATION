import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java TopologicalSortTest */
public final class TopologicalSortTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    static boolean valid(List<Integer> order, List<List<Integer>> adj) {
        int n = adj.size();
        if (order.size() != n) return false;
        int[] pos = new int[n];
        Arrays.fill(pos, -1);
        for (int k = 0; k < n; k++) { if (pos[order.get(k)] != -1) return false; pos[order.get(k)] = k; }
        for (int u = 0; u < n; u++) for (int v : adj.get(u)) if (pos[u] >= pos[v]) return false;
        return true;
    }

    static boolean cyclic(List<List<Integer>> adj) {
        try { TopologicalSort.sort(adj); return false; } catch (IllegalStateException e) { return true; }
    }

    /** Brute force: does any permutation of 0..n-1 respect every edge? */
    static boolean anyValid(List<Integer> prefix, boolean[] used, List<List<Integer>> adj) {
        if (prefix.size() == adj.size()) return valid(prefix, adj);
        for (int v = 0; v < adj.size(); v++) {
            if (used[v]) continue;
            used[v] = true; prefix.add(v);
            boolean ok = anyValid(prefix, used, adj);
            prefix.remove(prefix.size() - 1); used[v] = false;
            if (ok) return true;
        }
        return false;
    }

    public static void main(String[] args) throws Exception {
        check(TopologicalSort.sort(new ArrayList<>()).order.isEmpty(), "empty");
        check(TopologicalSort.sort(List.of(new ArrayList<>(), new ArrayList<>())).order.equals(List.of(1, 0)), "two roots");
        check(cyclic(List.of(List.of(0))), "self-loop");
        check(cyclic(List.of(List.of(1), List.of(2), List.of(0))), "3-cycle");

        Random rng = new Random(5);
        for (int trial = 0; trial < 300; trial++) {
            int n = 1 + rng.nextInt(12);
            List<Integer> perm = new ArrayList<>();
            for (int i = 0; i < n; i++) perm.add(i);
            Collections.shuffle(perm, rng);
            List<List<Integer>> adj = new ArrayList<>();
            for (int i = 0; i < n; i++) adj.add(new ArrayList<>());
            for (int i = 0; i < n; i++) for (int j = i + 1; j < n; j++) if (rng.nextDouble() < 0.3) adj.get(perm.get(i)).add(perm.get(j));
            TopologicalSort.Result r = TopologicalSort.sort(adj);
            boolean ok = valid(r.order, adj);
            for (int k = 0; k + 1 < n; k++) ok &= r.f[r.order.get(k)] > r.f[r.order.get(k + 1)];
            check(ok, "random DAG " + trial);
        }
        for (int trial = 0; trial < 300; trial++) {
            int n = 1 + rng.nextInt(6);
            List<List<Integer>> adj = new ArrayList<>();
            for (int u = 0; u < n; u++) {
                List<Integer> l = new ArrayList<>();
                for (int v = 0; v < n; v++) if (rng.nextDouble() < 0.25) l.add(v);
                adj.add(l);
            }
            boolean brute = anyValid(new ArrayList<>(), new boolean[n], adj);
            check(brute == !cyclic(adj) && (!brute || valid(TopologicalSort.sort(adj).order, adj)), "brute force " + trial);
        }

        TopologicalSort.Digraph g = TopologicalSort.load(Path.of("../data/etl_jobs.csv"));
        TopologicalSort.Result r = TopologicalSort.sort(g.adj);
        List<String> order = new ArrayList<>();
        for (int v : r.order) order.add(g.names.get(v));
        check(order.equals(List.of("fx_rates", "card_ext", "core_ext", "clean_txn", "aml", "risk", "gl_post", "mis_rpt", "dashboard")), "etl order");
        check(Arrays.equals(r.f, new int[] { 14, 13, 16, 8, 10, 12, 18, 7, 6 }), "etl finish times");
        System.out.println("All " + passed + " checks passed.");
    }
}
