import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.StringJoiner;

/**
 * Edmonds-Karp algorithm (CLRS 4th ed., Section 24.2): Ford-Fulkerson with shortest (BFS) augmenting paths,
 * O(V E^2). Problem: maximum data throughput (Gbit/s) from a Cyberjaya data centre to a Johor data centre.
 * As in CLRS, antiparallel edges are not allowed.
 *
 * Shared conventions with the Python version: vertices are numbered by first appearance in the file; edge i
 * adds the forward residual arc (i, +1) to Adj[u_i] and the reverse arc (i, -1) to Adj[v_i], in file order;
 * BFS scans arcs in Adj order and the first arc to reach a vertex sets its predecessor.
 *
 * Run: javac EdmondsKarp.java && java EdmondsKarp ../data/fibre_links.csv
 */
public final class EdmondsKarp {
    public record Edge(int u, int v, int c) { }

    /** Residual arc: edge index and direction (+1 forward, -1 reverse). */
    public record Arc(int edge, int dir) { }

    public record Augmentation(List<Arc> path, int cf) { }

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

    /** Path finder: returns an s-t path in G_f, or null. */
    public interface PathFinder { List<Arc> find(Network g, int[] f, int s, int t); }

    private EdmondsKarp() { }

    static int head(Network g, Arc a) { Edge e = g.edges.get(a.edge()); return a.dir() > 0 ? e.v() : e.u(); }

    static int tail(Network g, Arc a) { Edge e = g.edges.get(a.edge()); return a.dir() > 0 ? e.u() : e.v(); }

    static int cf(Network g, int[] f, Arc a) { Edge e = g.edges.get(a.edge()); return a.dir() > 0 ? e.c() - f[a.edge()] : f[a.edge()]; }

    /** A shortest s-t path in G_f by breadth-first search. */
    public static List<Arc> bfsPath(Network g, int[] f, int s, int t) {
        int n = g.names.size();
        int[] d = new int[n];
        Arc[] via = new Arc[n];
        Arrays.fill(d, -1);
        d[s] = 0;
        ArrayDeque<Integer> q = new ArrayDeque<>(List.of(s));
        while (!q.isEmpty() && d[t] < 0) {
            int u = q.poll();
            for (Arc a : g.adj.get(u)) {
                int v = head(g, a);
                if (cf(g, f, a) > 0 && d[v] < 0) { d[v] = d[u] + 1; via[v] = a; q.add(v); }
            }
        }
        if (d[t] < 0) return null;
        List<Arc> path = new ArrayList<>();
        for (int v = t; v != s; v = tail(g, via[v])) path.add(via[v]);
        Collections.reverse(path);
        return path;
    }

    /** First s-t path found by depth-first search (basic Ford-Fulkerson), for comparison. */
    public static List<Arc> dfsPath(Network g, int[] f, int s, int t) {
        List<Arc> path = new ArrayList<>();
        return visit(g, f, s, t, new boolean[g.names.size()], path) ? path : null;
    }

    private static boolean visit(Network g, int[] f, int u, int t, boolean[] seen, List<Arc> path) {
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

    /** CLRS FORD-FULKERSON with a pluggable path finder. */
    public static Result fordFulkerson(Network g, int s, int t, PathFinder finder) {
        int[] f = new int[g.edges.size()];
        List<Augmentation> aug = new ArrayList<>();
        List<Arc> p;
        while ((p = finder.find(g, f, s, t)) != null) {
            int c = Integer.MAX_VALUE;
            for (Arc a : p) c = Math.min(c, cf(g, f, a));        // c_f(p)
            for (Arc a : p) f[a.edge()] += a.dir() > 0 ? c : -c;  // push, or cancel on the reverse edge
            aug.add(new Augmentation(p, c));
        }
        int value = 0;
        for (int i = 0; i < g.edges.size(); i++) {
            if (g.edges.get(i).u() == s) value += f[i];
            if (g.edges.get(i).v() == s) value -= f[i];
        }
        return new Result(value, f, aug);
    }

    public static Result edmondsKarp(Network g, int s, int t) { return fordFulkerson(g, s, t, EdmondsKarp::bfsPath); }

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
        Network g = load(Path.of(args.length > 0 ? args[0] : "../data/fibre_links.csv"));
        int s = g.names.indexOf("CYB"), t = g.names.indexOf("JHB");
        Result r = edmondsKarp(g, s, t);
        int k = 1;
        for (Augmentation a : r.augmentations()) {
            StringJoiner j = new StringJoiner(" -> ");
            j.add(g.names.get(s));
            for (Arc arc : a.path()) j.add(g.names.get(head(g, arc)));
            System.out.println("Path " + k++ + " (" + a.path().size() + " links): " + j + " (+" + a.cf() + ")");
        }
        StringJoiner fl = new StringJoiner(", ");
        for (int i = 0; i < g.edges.size(); i++) {
            Edge e = g.edges.get(i);
            fl.add(g.names.get(e.u()) + "->" + g.names.get(e.v()) + " " + r.f()[i] + "/" + e.c());
        }
        System.out.println("Flow: " + fl);
        boolean[] S = minCutSide(g, r.f(), s);
        StringJoiner side = new StringJoiner(", "), cut = new StringJoiner(", ");
        for (int v = 0; v < S.length; v++) if (S[v]) side.add(g.names.get(v));
        for (Edge e : g.edges) if (S[e.u()] && !S[e.v()]) cut.add(g.names.get(e.u()) + "->" + g.names.get(e.v()));
        System.out.println("Max throughput: " + r.value() + " Gbit/s  Augmenting paths: " + r.augmentations().size()
                + "  Min cut: {" + side + "} -> " + cut + " capacity " + cutCapacity(g, S));
    }
}
