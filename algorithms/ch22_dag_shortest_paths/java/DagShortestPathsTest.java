import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java DagShortestPathsTest */
public final class DagShortestPathsTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    static final long INF = DagShortestPaths.INF;

    static List<List<DagShortestPaths.Arc>> randomDag(Random rng, int n, double p, int lo, int hi) {
        List<Integer> perm = new ArrayList<>();
        for (int i = 0; i < n; i++) perm.add(i);
        Collections.shuffle(perm, rng);
        List<List<DagShortestPaths.Arc>> adj = new ArrayList<>();
        for (int i = 0; i < n; i++) adj.add(new ArrayList<>());
        for (int i = 0; i < n; i++)
            for (int j = i + 1; j < n; j++)
                if (rng.nextDouble() < p) adj.get(perm.get(i)).add(new DagShortestPaths.Arc(perm.get(j), lo + rng.nextInt(hi - lo + 1)));
        return adj;
    }

    /** Minimum and maximum path weight from s to every vertex, by enumerating all paths. */
    static void brute(List<List<DagShortestPaths.Arc>> adj, int u, long total, long[] mn, long[] mx) {
        mn[u] = Math.min(mn[u], total);
        mx[u] = Math.max(mx[u], total);
        for (DagShortestPaths.Arc a : adj.get(u)) brute(adj, a.v(), total + a.w(), mn, mx);
    }

    public static void main(String[] args) throws Exception {
        // single vertex, unreachable vertex
        DagShortestPaths.Result r = DagShortestPaths.dagShortestPaths(List.of(List.of()), 0);
        check(r.d()[0] == 0 && r.pi()[0] == -1, "single vertex");
        r = DagShortestPaths.dagShortestPaths(List.of(List.of(new DagShortestPaths.Arc(1, 3)), List.of(),
                List.of(new DagShortestPaths.Arc(1, -9))), 0);
        check(Arrays.equals(r.d(), new long[] { 0, 3, INF }) && r.pi()[2] == -1, "unreachable");
        // a cycle is rejected
        boolean threw = false;
        try {
            DagShortestPaths.topologicalSort(List.of(List.of(new DagShortestPaths.Arc(1, 1)),
                    List.of(new DagShortestPaths.Arc(0, 1))));
        } catch (IllegalArgumentException e) { threw = true; }
        check(threw, "cycle rejected");
        // seeded random DAGs against path enumeration (shortest and longest)
        Random rng = new Random(22);
        for (int t = 0; t < 300; t++) {
            int n = 1 + rng.nextInt(8), s = rng.nextInt(n);
            List<List<DagShortestPaths.Arc>> adj = randomDag(rng, n, 0.45, -6, 9);
            long[] mn = new long[n], mx = new long[n];
            Arrays.fill(mn, INF);
            Arrays.fill(mx, Long.MIN_VALUE);
            brute(adj, s, 0, mn, mx);
            r = DagShortestPaths.dagShortestPaths(adj, s);
            check(Arrays.equals(r.d(), mn), "random shortest " + t);
            int[] rank = new int[n];
            for (int i = 0; i < n; i++) rank[r.order()[i]] = i;
            boolean topo = true;
            for (int u = 0; u < n; u++) for (DagShortestPaths.Arc a : adj.get(u)) topo &= rank[u] < rank[a.v()];
            check(topo, "random topological order " + t);
            List<List<DagShortestPaths.Arc>> neg = new ArrayList<>();
            for (List<DagShortestPaths.Arc> out : adj) {
                List<DagShortestPaths.Arc> o = new ArrayList<>();
                for (DagShortestPaths.Arc a : out) o.add(new DagShortestPaths.Arc(a.v(), -a.w()));
                neg.add(o);
            }
            long[] dn = DagShortestPaths.dagShortestPaths(neg, s).d();
            boolean ok = true;
            for (int v = 0; v < n; v++) ok &= dn[v] == INF ? mx[v] == Long.MIN_VALUE : -dn[v] == mx[v];
            check(ok, "random longest " + t);
        }
        // the real project
        DagShortestPaths.Project p = DagShortestPaths.load(Path.of("../data/project_tasks.csv"));
        r = DagShortestPaths.criticalPath(p, "S");
        StringBuilder o = new StringBuilder();
        for (int u : r.order()) o.append(p.names.get(u));
        check(o.toString().equals("SRUBIAL"), "topological order");
        check(Arrays.equals(r.d(), new long[] { 0, -5, -17, -13, -27, -21, -29 }), "earliest days");
        List<String> path = DagShortestPaths.pathTo(r.pi(), p.names.indexOf("L")).stream().map(p.names::get).toList();
        check(path.equals(List.of("S", "R", "B", "I", "A", "L")), "critical path");
        System.out.println("All " + passed + " checks passed.");
    }
}
