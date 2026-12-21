import java.nio.file.Path;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java TransitiveClosureTest */
public final class TransitiveClosureTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    static int[][] bfsClosure(int n, List<int[]> edges) {
        int[][] t = new int[n][n];
        for (int s = 0; s < n; s++) {
            t[s][s] = 1;
            ArrayDeque<Integer> q = new ArrayDeque<>(List.of(s));
            while (!q.isEmpty()) {
                int u = q.poll();
                for (int[] e : edges) if (e[0] == u && t[s][e[1]] == 0) { t[s][e[1]] = 1; q.add(e[1]); }
            }
        }
        return t;
    }

    public static void main(String[] args) throws Exception {
        check(Arrays.deepEquals(TransitiveClosure.closure(1, List.of()).t, new int[][] {{1}}), "single vertex");
        check(Arrays.deepEquals(TransitiveClosure.closure(3, List.of(new int[] {0, 1}, new int[] {1, 2})).t,
                new int[][] {{1, 1, 1}, {0, 1, 1}, {0, 0, 1}}), "chain");
        List<int[]> cyc = new ArrayList<>();
        for (int i = 0; i < 5; i++) cyc.add(new int[] {i, (i + 1) % 5});
        check(TransitiveClosure.mutualPairs(TransitiveClosure.closure(5, cyc).t).size() == 10, "cycle all mutual");
        Random rng = new Random(3);
        for (int trial = 0; trial < 150; trial++) {
            int n = 1 + rng.nextInt(9);
            List<int[]> edges = new ArrayList<>();
            for (int u = 0; u < n; u++)
                for (int v = 0; v < n; v++) if (u != v && rng.nextDouble() < 0.2) edges.add(new int[] {u, v});
            check(Arrays.deepEquals(TransitiveClosure.closure(n, edges).t, bfsClosure(n, edges)), "random vs BFS " + trial);
        }
        TransitiveClosure.Graph g = TransitiveClosure.load(Path.of("../data/approval_rights.csv"));
        check(g.names().equals(List.of("CFO", "FC", "APM", "ARM", "APC", "ARC")), "role order");
        TransitiveClosure.Result r = TransitiveClosure.closure(6, g.edges());
        check(Arrays.deepEquals(r.t, new int[][] {{1, 1, 1, 1, 1, 1}, {0, 1, 1, 1, 1, 1}, {0, 0, 1, 1, 1, 1},
                {0, 0, 1, 1, 1, 1}, {0, 0, 0, 0, 1, 0}, {0, 0, 0, 0, 0, 1}}), "approval closure");
        check(Arrays.equals(r.added, new int[] {0, 2, 3, 3, 0, 0}), "added per round");
        check(TransitiveClosure.report(g).get(TransitiveClosure.report(g).size() - 1).equals("Mutual approvers (SoD risk): APM-ARM"), "SoD flag");
        System.out.println("All " + passed + " checks passed.");
    }
}
