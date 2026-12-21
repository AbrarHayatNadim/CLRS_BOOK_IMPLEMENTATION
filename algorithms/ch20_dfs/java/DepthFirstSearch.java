import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;

/**
 * Depth-first search with discovery/finish times and edge classification
 * (CLRS 4th ed., Section 20.3): find circular imports between the modules of a
 * payment-reconciliation service. Back edges are exactly the cycles' closing edges.
 *
 * Graph convention (same as the Python version): vertices are numbered in order of first
 * appearance in the edge file, DFS's outer loop uses that order, adjacency lists are in file order.
 *
 * Run: javac DepthFirstSearch.java && java DepthFirstSearch ../data/imports.csv
 */
public final class DepthFirstSearch {
    static final int WHITE = 0, GRAY = 1, BLACK = 2;
    public static final String TREE = "tree", BACK = "back", FORWARD = "forward", CROSS = "cross";

    public static final class Digraph {
        public final List<String> names = new ArrayList<>();
        public final List<List<Integer>> adj = new ArrayList<>();

        int vertex(String name) {
            int i = names.indexOf(name);
            if (i >= 0) return i;
            names.add(name);
            adj.add(new ArrayList<>());
            return names.size() - 1;
        }

        void addEdge(String a, String b) {
            int u = vertex(a), v = vertex(b);
            adj.get(u).add(v);
        }
    }

    public record Edge(int u, int v, String kind) { }

    public static final class Result {
        public final int[] d, f, pi;
        public final List<Edge> edges = new ArrayList<>();
        Result(int n) { d = new int[n]; f = new int[n]; pi = new int[n]; Arrays.fill(pi, -1); }
    }

    private final List<List<Integer>> adj;
    private final int[] color;
    private final Result res;
    private int time = 0;

    private DepthFirstSearch(List<List<Integer>> adj) {
        this.adj = adj;
        this.color = new int[adj.size()];
        this.res = new Result(adj.size());
    }

    /** CLRS DFS(G) with edge classification. */
    public static Result dfs(List<List<Integer>> adj) {
        DepthFirstSearch s = new DepthFirstSearch(adj);
        for (int u = 0; u < adj.size(); u++)             // CLRS: for each vertex u in G.V
            if (s.color[u] == WHITE) s.visit(u);
        return s.res;
    }

    /** CLRS DFS-VISIT(G, u). */
    private void visit(int u) {
        res.d[u] = ++time;                               // u.d = time
        color[u] = GRAY;
        for (int v : adj.get(u)) {
            String kind;
            if (color[v] == WHITE) kind = TREE;
            else if (color[v] == GRAY) kind = BACK;      // v is an ancestor still open: cycle
            else kind = res.d[u] < res.d[v] ? FORWARD : CROSS;
            res.edges.add(new Edge(u, v, kind));
            if (kind.equals(TREE)) {
                res.pi[v] = u;
                visit(v);
            }
        }
        color[u] = BLACK;
        res.f[u] = ++time;                               // u.f = time
    }

    /** For every back edge (u, v), the cycle v -> ... -> u -> v from the tree path. */
    public static List<List<Integer>> cycles(Result r) {
        List<List<Integer>> out = new ArrayList<>();
        for (Edge e : r.edges) {
            if (!e.kind().equals(BACK)) continue;
            List<Integer> path = new ArrayList<>(List.of(e.u()));
            while (path.get(path.size() - 1) != e.v()) path.add(r.pi[path.get(path.size() - 1)]);
            Collections.reverse(path);
            path.add(e.v());
            out.add(path);
        }
        return out;
    }

    static Digraph load(Path csv) throws IOException {
        Digraph g = new Digraph();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",");
            g.addEdge(f[0], f[1]);
        }
        return g;
    }

    public static void main(String[] args) throws IOException {
        Digraph g = load(Path.of(args.length > 0 ? args[0] : "../data/imports.csv"));
        Result r = dfs(g.adj);
        List<String> t = new ArrayList<>();
        for (int v = 0; v < g.names.size(); v++) t.add(g.names.get(v) + " " + r.d[v] + "/" + r.f[v]);
        System.out.println("Times d/f: " + String.join(", ", t));
        List<String> c = new ArrayList<>();
        for (String k : new String[] { TREE, BACK, FORWARD, CROSS }) {
            int n = 0;
            for (Edge e : r.edges) if (e.kind().equals(k)) n++;
            c.add(k + " " + n);
        }
        System.out.println("Edges: " + String.join(", ", c));
        for (List<Integer> cyc : cycles(r)) {
            List<String> names = new ArrayList<>();
            for (int x : cyc) names.add(g.names.get(x));
            System.out.println("Circular import: " + String.join(" -> ", names));
        }
    }
}
