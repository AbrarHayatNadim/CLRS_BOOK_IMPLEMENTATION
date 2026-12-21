import java.nio.file.Path;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java FordFulkersonTest */
public final class FordFulkersonTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    static FordFulkerson.Network random(Random rng, int n) {
        List<FordFulkerson.Edge> e = new ArrayList<>();
        for (int u = 0; u < n; u++)
            for (int v = u + 1; v < n; v++)
                if (rng.nextDouble() < 0.65) {
                    boolean fw = rng.nextDouble() < 0.75;
                    e.add(new FordFulkerson.Edge(fw ? u : v, fw ? v : u, rng.nextInt(10)));
                }
        Collections.shuffle(e, rng);
        List<String> names = new ArrayList<>();
        for (int i = 0; i < n; i++) names.add("v" + i);
        return new FordFulkerson.Network(names, e);
    }

    static int bruteMinCut(FordFulkerson.Network g, int s, int t) {
        int n = g.names.size(), best = Integer.MAX_VALUE;
        for (int mask = 0; mask < (1 << n); mask++) {
            if ((mask >> s & 1) == 0 || (mask >> t & 1) == 1) continue;
            boolean[] S = new boolean[n];
            for (int v = 0; v < n; v++) S[v] = (mask >> v & 1) == 1;
            best = Math.min(best, FordFulkerson.cutCapacity(g, S));
        }
        return best;
    }

    static int bfsMaxFlow(FordFulkerson.Network g, int s, int t) {
        int n = g.names.size(), total = 0;
        int[][] cap = new int[n][n];
        for (FordFulkerson.Edge e : g.edges) cap[e.u()][e.v()] += e.c();
        while (true) {
            int[] par = new int[n];
            Arrays.fill(par, -1);
            par[s] = s;
            ArrayDeque<Integer> q = new ArrayDeque<>(List.of(s));
            while (!q.isEmpty() && par[t] == -1) {
                int u = q.poll();
                for (int v = 0; v < n; v++) if (par[v] == -1 && cap[u][v] > 0) { par[v] = u; q.add(v); }
            }
            if (par[t] == -1) return total;
            int b = Integer.MAX_VALUE;
            for (int v = t; v != s; v = par[v]) b = Math.min(b, cap[par[v]][v]);
            for (int v = t; v != s; v = par[v]) { cap[par[v]][v] -= b; cap[v][par[v]] += b; }
            total += b;
        }
    }

    static boolean validFlow(FordFulkerson.Network g, int[] f, int s, int t) {
        int n = g.names.size();
        int[] net = new int[n];
        for (int i = 0; i < g.edges.size(); i++) {
            FordFulkerson.Edge e = g.edges.get(i);
            if (f[i] < 0 || f[i] > e.c()) return false;
            net[e.u()] -= f[i];
            net[e.v()] += f[i];
        }
        for (int v = 0; v < n; v++) if (v != s && v != t && net[v] != 0) return false;
        return true;
    }

    public static void main(String[] args) throws Exception {
        FordFulkerson.Network one = new FordFulkerson.Network(List.of("s", "t"), List.of(new FordFulkerson.Edge(0, 1, 5)));
        check(FordFulkerson.maxFlow(one, 0, 1).value() == 5, "single edge");
        check(FordFulkerson.maxFlow(new FordFulkerson.Network(List.of("s", "t"), List.of()), 0, 1).value() == 0, "no edges");
        boolean threw = false;
        try { new FordFulkerson.Network(List.of("a", "b"), List.of(new FordFulkerson.Edge(0, 1, 1), new FordFulkerson.Edge(1, 0, 1))); }
        catch (IllegalArgumentException e) { threw = true; }
        check(threw, "antiparallel rejected");

        Random rng = new Random(7);
        for (int trial = 0; trial < 300; trial++) {
            int n = 2 + rng.nextInt(8), s = 0, t = n - 1;
            FordFulkerson.Network g = random(rng, n);
            FordFulkerson.Result r = FordFulkerson.maxFlow(g, s, t);
            check(validFlow(g, r.f(), s, t), "capacity and conservation " + trial);
            check(r.value() == bruteMinCut(g, s, t), "max-flow = min-cut " + trial);
            check(r.value() == bfsMaxFlow(g, s, t), "agrees with Edmonds-Karp " + trial);
            boolean[] S = FordFulkerson.minCutSide(g, r.f(), s);
            check(!S[t] && FordFulkerson.cutCapacity(g, S) == r.value(), "residual cut is minimum " + trial);
        }

        FordFulkerson.Network g = FordFulkerson.load(Path.of("../data/supply_network.csv"));
        int s = g.names.indexOf("PEN"), t = g.names.indexOf("JB");
        FordFulkerson.Result r = FordFulkerson.maxFlow(g, s, t);
        check(r.value() == 16, "supply network max flow");
        check(r.augmentations().size() == 6, "six augmenting paths");
        int[] cfs = r.augmentations().stream().mapToInt(FordFulkerson.Augmentation::cf).toArray();
        check(Arrays.equals(cfs, new int[] { 4, 6, 1, 2, 2, 1 }), "path capacities");
        check(Arrays.equals(r.f(), new int[] { 11, 4, 5, 7, 6, 4, 3, 7, 3 }), "final flow");
        boolean[] S = FordFulkerson.minCutSide(g, r.f(), s);
        check(S[g.names.indexOf("IPH")] && S[g.names.indexOf("KUA")] && !S[g.names.indexOf("KL")], "cut side");
        check(FordFulkerson.cutCapacity(g, S) == 16, "cut capacity");
        System.out.println("All " + passed + " checks passed.");
    }
}
