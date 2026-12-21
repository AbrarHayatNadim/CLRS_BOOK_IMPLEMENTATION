import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Random;
import java.util.Set;

/** Dependency-free tests. Run: javac *.java && java KruskalTest */
public final class KruskalTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    static int weight(List<Kruskal.Edge> es) { int s = 0; for (Kruskal.Edge e : es) s += e.w(); return s; }

    static int components(int n, List<Kruskal.Edge> es) {
        Kruskal.DisjointSet ds = new Kruskal.DisjointSet(n);
        for (Kruskal.Edge e : es) ds.union(e.u(), e.v());
        Set<Integer> roots = new HashSet<>();
        for (int x = 0; x < n; x++) roots.add(ds.findSet(x));
        return roots.size();
    }

    static boolean acyclic(int n, List<Kruskal.Edge> es) {
        Kruskal.DisjointSet ds = new Kruskal.DisjointSet(n);
        for (Kruskal.Edge e : es) { if (ds.findSet(e.u()) == ds.findSet(e.v())) return false; ds.union(e.u(), e.v()); }
        return true;
    }

    /** Reference: minimum weight over all (n-1)-edge subsets that form a spanning tree; -1 if none. */
    static int brute(int n, List<Kruskal.Edge> es) {
        int m = es.size(), best = -1;
        for (int mask = 0; mask < (1 << m); mask++) {
            if (Integer.bitCount(mask) != n - 1) continue;
            List<Kruskal.Edge> sub = new ArrayList<>();
            for (int k = 0; k < m; k++) if ((mask >> k & 1) == 1) sub.add(es.get(k));
            if (acyclic(n, sub)) { int w = weight(sub); if (best == -1 || w < best) best = w; }
        }
        return best;
    }

    public static void main(String[] args) throws Exception {
        check(Kruskal.mst(1, List.of()).isEmpty(), "single town");
        check(Kruskal.mst(2, List.of(new Kruskal.Edge(0, 1, 5), new Kruskal.Edge(0, 1, 3))).equals(List.of(new Kruskal.Edge(0, 1, 3))), "parallel edges");
        check(Kruskal.mst(2, List.of(new Kruskal.Edge(0, 0, 1), new Kruskal.Edge(0, 1, 4))).equals(List.of(new Kruskal.Edge(0, 1, 4))), "self-loop");

        Random rng = new Random(21);
        for (int trial = 0; trial < 300; trial++) {
            int n = 1 + rng.nextInt(6);
            List<Kruskal.Edge> es = new ArrayList<>();
            for (int u = 0; u < n; u++) for (int v = u + 1; v < n; v++) if (rng.nextDouble() < 0.6) es.add(new Kruskal.Edge(u, v, 1 + rng.nextInt(9)));
            List<Kruskal.Edge> a = Kruskal.mst(n, es);
            int comps = components(n, es);
            boolean ok = a.size() == n - comps && acyclic(n, a);
            if (comps == 1) ok &= weight(a) == brute(n, es);
            check(ok, "random graph " + trial);
        }

        Kruskal.Network net = Kruskal.load(Path.of("../data/fibre_routes.csv"));
        List<Kruskal.Edge> a = Kruskal.mst(net.names.size(), net.edges);
        List<String> got = new ArrayList<>();
        for (Kruskal.Edge e : a) got.add(net.names.get(e.u()) + "-" + net.names.get(e.v()));
        check(got.equals(List.of("DHK-NGJ", "NGJ-MSG", "DHK-GZP", "NSD-NGJ", "DHK-MNK", "NSD-KSG", "GZP-TGL")), "fibre links");
        check(weight(a) == 315 && brute(net.names.size(), net.edges) == 315, "fibre total vs brute force");
        System.out.println("All " + passed + " checks passed.");
    }
}
