import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java EdmondsKarpTest */
public final class EdmondsKarpTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    static EdmondsKarp.Network random(Random rng, int n) {
        List<EdmondsKarp.Edge> e = new ArrayList<>();
        for (int u = 0; u < n; u++)
            for (int v = u + 1; v < n; v++)
                if (rng.nextDouble() < 0.65) {
                    boolean fw = rng.nextDouble() < 0.75;
                    e.add(new EdmondsKarp.Edge(fw ? u : v, fw ? v : u, rng.nextInt(10)));
                }
        Collections.shuffle(e, rng);
        List<String> names = new ArrayList<>();
        for (int i = 0; i < n; i++) names.add("v" + i);
        return new EdmondsKarp.Network(names, e);
    }

    static int bruteMinCut(EdmondsKarp.Network g, int s, int t) {
        int n = g.names.size(), best = Integer.MAX_VALUE;
        for (int mask = 0; mask < (1 << n); mask++) {
            if ((mask >> s & 1) == 0 || (mask >> t & 1) == 1) continue;
            boolean[] S = new boolean[n];
            for (int v = 0; v < n; v++) S[v] = (mask >> v & 1) == 1;
            best = Math.min(best, EdmondsKarp.cutCapacity(g, S));
        }
        return best;
    }

    static boolean validFlow(EdmondsKarp.Network g, int[] f, int s, int t) {
        int[] net = new int[g.names.size()];
        for (int i = 0; i < g.edges.size(); i++) {
            EdmondsKarp.Edge e = g.edges.get(i);
            if (f[i] < 0 || f[i] > e.c()) return false;
            net[e.u()] -= f[i];
            net[e.v()] += f[i];
        }
        for (int v = 0; v < net.length; v++) if (v != s && v != t && net[v] != 0) return false;
        return true;
    }

    public static void main(String[] args) throws Exception {
        check(EdmondsKarp.edmondsKarp(new EdmondsKarp.Network(List.of("s", "t"), List.of()), 0, 1).value() == 0, "no edges");
        check(EdmondsKarp.edmondsKarp(new EdmondsKarp.Network(List.of("s", "t"),
                List.of(new EdmondsKarp.Edge(0, 1, 5))), 0, 1).value() == 5, "single edge");
        boolean threw = false;
        try { new EdmondsKarp.Network(List.of("a", "b"), List.of(new EdmondsKarp.Edge(0, 1, 1), new EdmondsKarp.Edge(1, 0, 1))); }
        catch (IllegalArgumentException e) { threw = true; }
        check(threw, "antiparallel rejected");

        Random rng = new Random(11);
        for (int trial = 0; trial < 300; trial++) {
            int n = 2 + rng.nextInt(8), s = 0, t = n - 1;
            EdmondsKarp.Network g = random(rng, n);
            EdmondsKarp.Result r = EdmondsKarp.edmondsKarp(g, s, t);
            check(validFlow(g, r.f(), s, t), "capacity and conservation " + trial);
            check(r.value() == bruteMinCut(g, s, t), "max-flow = min-cut " + trial);
            check(r.value() == EdmondsKarp.fordFulkerson(g, s, t, EdmondsKarp::dfsPath).value(), "agrees with DFS " + trial);
            int prev = 0;
            boolean mono = true;
            for (EdmondsKarp.Augmentation a : r.augmentations()) { mono &= a.path().size() >= prev; prev = a.path().size(); }
            check(mono, "path lengths never decrease " + trial);
            boolean[] S = EdmondsKarp.minCutSide(g, r.f(), s);
            check(!S[t] && EdmondsKarp.cutCapacity(g, S) == r.value(), "residual cut is minimum " + trial);
        }

        EdmondsKarp.Network g = EdmondsKarp.load(Path.of("../data/fibre_links.csv"));
        int s = g.names.indexOf("CYB"), t = g.names.indexOf("JHB");
        EdmondsKarp.Result r = EdmondsKarp.edmondsKarp(g, s, t);
        check(r.value() == 8, "fibre max flow");
        int[] lens = r.augmentations().stream().mapToInt(a -> a.path().size()).toArray();
        check(java.util.Arrays.equals(lens, new int[] { 3, 3, 4, 6 }), "path lengths 3,3,4,6");
        check(r.augmentations().get(3).path().stream().anyMatch(a -> a.dir() < 0), "path 4 uses a reverse arc");
        boolean[] S = EdmondsKarp.minCutSide(g, r.f(), s);
        check(S[g.names.indexOf("PTJ")] && S[g.names.indexOf("SRB")] && S[g.names.indexOf("MLK")] && !S[g.names.indexOf("KL")], "cut side");
        check(EdmondsKarp.cutCapacity(g, S) == 8, "cut capacity");
        check(EdmondsKarp.fordFulkerson(g, s, t, EdmondsKarp::dfsPath).value() == 8, "DFS agrees on data");
        System.out.println("All " + passed + " checks passed.");
    }
}
