import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.StringJoiner;

/**
 * Maximum bipartite matching via maximum flow (CLRS 4th ed., Section 24.3): assign delivery drivers to orders
 * they are qualified for. Build G' with source s, sink t and unit capacities, run Ford-Fulkerson (DFS paths);
 * the (l, r) edges carrying flow form a maximum matching. O(VE).
 *
 * Shared conventions with the Python version: vertex 0 is s, then drivers, then orders, then t; edges are
 * all (s, l), then the (l, r) in file order, then all (r, t); edge i adds arc (i, +1) to Adj[u_i] and (i, -1)
 * to Adj[v_i]; DFS tries arcs in Adj order.
 *
 * Run: javac BipartiteMatchingFlow.java && java BipartiteMatchingFlow ../data/qualified.csv
 */
public final class BipartiteMatchingFlow {
    /** Residual arc: edge index and direction (+1 forward, -1 reverse). */
    public record Arc(int edge, int dir) { }

    /** Matching as (l, r) pairs sorted by l, and the number of augmenting paths. */
    public record Result(List<int[]> matching, int paths) { }

    static final class FlowNetwork {
        final int n;
        final List<int[]> edges = new ArrayList<>();     // {u, v, capacity}
        final List<List<Arc>> adj = new ArrayList<>();

        FlowNetwork(int n, List<int[]> edges) {
            this.n = n;
            this.edges.addAll(edges);
            for (int i = 0; i < n; i++) adj.add(new ArrayList<>());
            for (int i = 0; i < edges.size(); i++) {
                adj.get(edges.get(i)[0]).add(new Arc(i, 1));
                adj.get(edges.get(i)[1]).add(new Arc(i, -1));
            }
        }
    }

    private BipartiteMatchingFlow() { }

    /** G': s = 0, l -> 1 + l, r -> 1 + nl + r, t = 1 + nl + nr, all capacities 1. */
    static FlowNetwork build(int nl, int nr, List<int[]> pairs) {
        int t = 1 + nl + nr;
        List<int[]> e = new ArrayList<>();
        for (int l = 0; l < nl; l++) e.add(new int[] { 0, 1 + l, 1 });
        Set<Long> seen = new HashSet<>();
        for (int[] p : pairs) if (seen.add((long) p[0] << 32 | p[1])) e.add(new int[] { 1 + p[0], 1 + nl + p[1], 1 });
        for (int r = 0; r < nr; r++) e.add(new int[] { 1 + nl + r, t, 1 });
        return new FlowNetwork(t + 1, e);
    }

    static int head(FlowNetwork g, Arc a) { return g.edges.get(a.edge())[a.dir() > 0 ? 1 : 0]; }

    static int cf(FlowNetwork g, int[] f, Arc a) { return a.dir() > 0 ? g.edges.get(a.edge())[2] - f[a.edge()] : f[a.edge()]; }

    static boolean visit(FlowNetwork g, int[] f, int u, int t, boolean[] seen, List<Arc> path) {
        if (u == t) return true;
        seen[u] = true;
        for (Arc a : g.adj.get(u)) {
            int v = head(g, a);
            if (cf(g, f, a) > 0 && !seen[v]) {
                path.add(a);
                if (visit(g, f, v, t, seen, path)) return true;
                path.remove(path.size() - 1);
            }
        }
        return false;
    }

    /** Ford-Fulkerson on G' and read off the matching. */
    public static Result maximumMatching(int nl, int nr, List<int[]> pairs) {
        FlowNetwork g = build(nl, nr, pairs);
        int s = 0, t = g.n - 1, paths = 0;
        int[] f = new int[g.edges.size()];
        while (true) {
            List<Arc> p = new ArrayList<>();
            if (!visit(g, f, s, t, new boolean[g.n], p)) break;
            for (Arc a : p) f[a.edge()] += a.dir() > 0 ? 1 : -1;   // c_f(p) = 1 with unit capacities
            paths++;
        }
        List<int[]> m = new ArrayList<>();
        for (int i = 0; i < g.edges.size(); i++) {
            int[] e = g.edges.get(i);
            if (e[0] >= 1 && e[0] <= nl && e[1] != t && f[i] == 1) m.add(new int[] { e[0] - 1, e[1] - 1 - nl });
        }
        m.sort((a, b) -> a[0] != b[0] ? a[0] - b[0] : a[1] - b[1]);
        return new Result(m, paths);
    }

    /** Drivers, orders (in order of first appearance) and qualified (driver, order) index pairs. */
    public record Instance(List<String> drivers, List<String> orders, List<int[]> pairs) { }

    static Instance load(Path csv) throws IOException {
        List<String> lines = Files.readAllLines(csv);
        Map<String, Integer> di = new LinkedHashMap<>(), oi = new LinkedHashMap<>();
        List<int[]> pairs = new ArrayList<>();
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] x = line.split(",");
            di.putIfAbsent(x[0].trim(), di.size());
            oi.putIfAbsent(x[1].trim(), oi.size());
            pairs.add(new int[] { di.get(x[0].trim()), oi.get(x[1].trim()) });
        }
        return new Instance(new ArrayList<>(di.keySet()), new ArrayList<>(oi.keySet()), pairs);
    }

    public static void main(String[] args) throws IOException {
        Instance in = load(Path.of(args.length > 0 ? args[0] : "../data/qualified.csv"));
        List<String> drivers = in.drivers(), orders = in.orders();
        List<int[]> pairs = in.pairs();
        Result r = maximumMatching(drivers.size(), orders.size(), pairs);
        StringJoiner a = new StringJoiner(", ");
        boolean[] served = new boolean[orders.size()];
        for (int[] e : r.matching()) { a.add(drivers.get(e[0]) + "->" + orders.get(e[1])); served[e[1]] = true; }
        StringJoiner left = new StringJoiner(", ");
        for (int o = 0; o < orders.size(); o++) if (!served[o]) left.add(orders.get(o));
        System.out.println("Assignments: " + a);
        System.out.println("Orders served: " + r.matching().size() + " of " + orders.size() + "  Augmenting paths: " + r.paths()
                + "  Unserved: " + (left.length() == 0 ? "none" : left.toString()));
    }
}
