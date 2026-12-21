import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.StringJoiner;

/**
 * Ford-Fulkerson method (CLRS 4th ed., Section 24.2) with depth-first-search augmenting paths:
 * how many truckloads per day a Penang factory can ship to the Johor port through a capacitated road network.
 * O(E |f*|) with integer capacities. As in CLRS, antiparallel edges are not allowed.
 *
 * Shared conventions with the Python version: vertices are numbered by first appearance in the file; edge i
 * adds the forward residual arc (i, +1) to Adj[u_i] and the reverse arc (i, -1) to Adj[v_i], in file order;
 * DFS tries arcs in Adj order and stops at the first path to t.
 *
 * Run: javac FordFulkerson.java && java FordFulkerson ../data/supply_network.csv
 */
public final class FordFulkerson {
    /** Edge u -> v with capacity c. */
    public record Edge(int u, int v, int c) { }

    /** Residual arc: edge index and direction (+1 forward, -1 reverse). */
    public record Arc(int edge, int dir) { }

    /** Augmenting path and its residual capacity c_f(p). */
    public record Augmentation(List<Arc> path, int cf) { }

    /** Max-flow value, flow per edge, augmentations in order. */
    public record Result(int value, int[] f, List<Augmentation> augmentations) { }

    public static final class Network {
        public final List<String> names;
        public final List<Edge> edges;
        public final List<List<Arc>> adj = new ArrayList<>();

        public Network(List<String> names, List<Edge> edges) {
            Set<Long> seen = new HashSet<>();
            for (Edge e : edges) {
                if (e.u() == e.v() || e.c() < 0 || seen.contains(key(e.u(), e.v())) || seen.contains(key(e.v(), e.u())))
                    throw new IllegalArgumentException("self-loop, negative capacity, parallel or antiparallel edge");
                seen.add(key(e.u(), e.v()));
            }
            this.names = names;
            this.edges = edges;
            for (int i = 0; i < names.size(); i++) adj.add(new ArrayList<>());
            for (int i = 0; i < edges.size(); i++) {
                adj.get(edges.get(i).u()).add(new Arc(i, 1));
                adj.get(edges.get(i).v()).add(new Arc(i, -1));
            }
        }

        private static long key(int u, int v) { return ((long) u << 32) | v; }
    }

    private FordFulkerson() { }

    /** Head vertex of a residual arc. */
    static int head(Network g, Arc a) { Edge e = g.edges.get(a.edge()); return a.dir() > 0 ? e.v() : e.u(); }

    /** Residual capacity c_f of a residual arc. */
    static int cf(Network g, int[] f, Arc a) { Edge e = g.edges.get(a.edge()); return a.dir() > 0 ? e.c() - f[a.edge()] : f[a.edge()]; }

    static boolean visit(Network g, int[] f, int u, int t, boolean[] seen, List<Arc> path) {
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

    /** First s-t path in the residual network found by DFS, or null. */
    public static List<Arc> dfsPath(Network g, int[] f, int s, int t) {
        List<Arc> path = new ArrayList<>();
        return visit(g, f, s, t, new boolean[g.names.size()], path) ? path : null;
    }

    /** CLRS FORD-FULKERSON. */
    public static Result maxFlow(Network g, int s, int t) {
        int[] f = new int[g.edges.size()];                      // (u, v).f = 0
        List<Augmentation> aug = new ArrayList<>();
        List<Arc> p;
        while ((p = dfsPath(g, f, s, t)) != null) {             // while a path p exists in G_f
            int c = Integer.MAX_VALUE;
            for (Arc a : p) c = Math.min(c, cf(g, f, a));       // c_f(p)
            for (Arc a : p) f[a.edge()] += a.dir() > 0 ? c : -c; // push, or cancel on the reverse edge
            aug.add(new Augmentation(p, c));
        }
        int value = 0;
        for (int i = 0; i < g.edges.size(); i++) {
            if (g.edges.get(i).u() == s) value += f[i];
            if (g.edges.get(i).v() == s) value -= f[i];
        }
        return new Result(value, f, aug);
    }

    /** S = vertices reachable from s in G_f. */
    public static boolean[] minCutSide(Network g, int[] f, int s) {
        boolean[] in = new boolean[g.names.size()];
        List<Integer> stack = new ArrayList<>(List.of(s));
        in[s] = true;
        while (!stack.isEmpty()) {
            int u = stack.remove(stack.size() - 1);
            for (Arc a : g.adj.get(u)) {
                int v = head(g, a);
                if (cf(g, f, a) > 0 && !in[v]) { in[v] = true; stack.add(v); }
            }
        }
        return in;
    }

    public static int cutCapacity(Network g, boolean[] S) {
        int c = 0;
        for (Edge e : g.edges) if (S[e.u()] && !S[e.v()]) c += e.c();
        return c;
    }

    static Network load(Path csv) throws IOException {
        List<String> names = new ArrayList<>();
        Map<String, Integer> idx = new HashMap<>();
        List<Edge> edges = new ArrayList<>();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] x = line.split(",");
            for (int k = 0; k < 2; k++) if (!idx.containsKey(x[k])) { idx.put(x[k], names.size()); names.add(x[k]); }
            edges.add(new Edge(idx.get(x[0]), idx.get(x[1]), Integer.parseInt(x[2].trim())));
        }
        return new Network(names, edges);
    }

    public static void main(String[] args) throws IOException {
        Network g = load(Path.of(args.length > 0 ? args[0] : "../data/supply_network.csv"));
        int s = g.names.indexOf("PEN"), t = g.names.indexOf("JB");
        Result r = maxFlow(g, s, t);
        int k = 1;
        for (Augmentation a : r.augmentations()) {
            StringJoiner j = new StringJoiner(" -> ");
            j.add(g.names.get(s));
            for (Arc arc : a.path()) j.add(g.names.get(head(g, arc)));
            System.out.println("Path " + k++ + ": " + j + " (+" + a.cf() + ")");
        }
        StringJoiner fl = new StringJoiner(", ");
        for (int i = 0; i < g.edges.size(); i++) {
            Edge e = g.edges.get(i);
            fl.add(g.names.get(e.u()) + "->" + g.names.get(e.v()) + " " + r.f()[i] + "/" + e.c());
        }
        System.out.println("Flow: " + fl);
        boolean[] S = minCutSide(g, r.f(), s);
        List<String> side = new ArrayList<>();
        for (int v = 0; v < S.length; v++) if (S[v]) side.add(g.names.get(v));
        System.out.println("Max flow: " + r.value() + " truckloads/day  Augmenting paths: " + r.augmentations().size()
                + "  Min cut: {" + String.join(", ", side) + "} capacity " + cutCapacity(g, S));
    }
}
