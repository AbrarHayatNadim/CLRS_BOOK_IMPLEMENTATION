import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java PrimTest */
public final class PrimTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    static List<List<int[]>> toAdj(int n, List<int[]> edges) {
        List<List<int[]>> adj = new ArrayList<>();
        for (int i = 0; i < n; i++) adj.add(new ArrayList<>());
        for (int[] e : edges) { adj.get(e[0]).add(new int[] { e[1], e[2] }); adj.get(e[1]).add(new int[] { e[0], e[2] }); }
        return adj;
    }

    static int find(int[] p, int x) { while (p[x] != x) x = p[x]; return x; }

    static boolean spanningTree(int n, List<int[]> es) {
        int[] p = new int[n];
        for (int i = 0; i < n; i++) p[i] = i;
        for (int[] e : es) { int a = find(p, e[0]), b = find(p, e[1]); if (a == b) return false; p[a] = b; }
        return es.size() == n - 1;
    }

    /** Reference: minimum weight over all (n-1)-edge subsets forming a spanning tree; -1 if none. */
    static int brute(int n, List<int[]> es) {
        int m = es.size(), best = -1;
        for (int mask = 0; mask < (1 << m); mask++) {
            if (Integer.bitCount(mask) != n - 1) continue;
            List<int[]> sub = new ArrayList<>();
            int w = 0;
            for (int k = 0; k < m; k++) if ((mask >> k & 1) == 1) { sub.add(es.get(k)); w += es.get(k)[2]; }
            if (spanningTree(n, sub) && (best == -1 || w < best)) best = w;
        }
        return best;
    }

    public static void main(String[] args) throws Exception {
        Random rng = new Random(2);
        int[] key = new int[40], orig = new int[40];
        for (int i = 0; i < 40; i++) key[i] = rng.nextInt(51);
        Prim.MinHeap h = new Prim.MinHeap(key);
        for (int v = 0; v < 40; v++) h.insert(v);
        for (int k = 0; k < 15; k++) { int v = rng.nextInt(40); h.decreaseKey(v, key[v] - rng.nextInt(11)); }
        System.arraycopy(key, 0, orig, 0, 40);
        int prev = Integer.MIN_VALUE, prevV = -1;
        boolean sorted = true;
        for (int k = 0; k < 40; k++) {
            int v = h.extractMin();
            sorted &= orig[v] > prev || (orig[v] == prev && v > prevV);
            prev = orig[v]; prevV = v;
        }
        check(sorted, "heap extracts in (key, vertex) order");

        Prim.Result unreach = Prim.mst(toAdj(3, List.<int[]>of(new int[] { 0, 1, 4 })), 0);
        check(unreach.key[2] == Prim.INF && unreach.pi[2] == -1 && unreach.key[1] == 4, "unreachable vertex");
        Prim.Result par = Prim.mst(toAdj(2, List.of(new int[] { 0, 1, 5 }, new int[] { 0, 1, 3 })), 0);
        check(par.key[1] == 3, "parallel edges");

        rng = new Random(21);
        for (int trial = 0; trial < 400; trial++) {
            int n = 1 + rng.nextInt(6);
            List<int[]> es = new ArrayList<>();
            for (int u = 0; u < n; u++) for (int v = u + 1; v < n; v++) if (rng.nextDouble() < 0.6) es.add(new int[] { u, v, 1 + rng.nextInt(9) });
            int best = brute(n, es);
            if (best == -1) continue;
            int r = rng.nextInt(n);
            Prim.Result res = Prim.mst(toAdj(n, es), r);
            List<int[]> tree = new ArrayList<>();
            int w = 0;
            for (int v = 0; v < n; v++) if (v != r) { tree.add(new int[] { res.pi[v], v, res.key[v] }); w += res.key[v]; }
            check(spanningTree(n, tree) && w == best, "random graph " + trial);
        }

        Prim.Graph g = Prim.load(Path.of("../data/power_lines.csv"));
        Prim.Result res = Prim.mst(g.adj, g.names.indexOf("SBN"));
        List<String> order = new ArrayList<>();
        for (int v : res.order) order.add(g.names.get(v));
        check(order.equals(List.of("SBN", "NLI", "RBU", "TPN", "PD", "KPH", "BHU", "KKL")), "extraction order");
        int total = 0;
        for (int v = 0; v < g.names.size(); v++) if (res.pi[v] != -1) total += res.key[v];
        check(total == 210, "total 210 km");
        System.out.println("All " + passed + " checks passed.");
    }
}
