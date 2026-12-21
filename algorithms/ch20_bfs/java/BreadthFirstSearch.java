import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

/**
 * Breadth-first search with PRINT-PATH (CLRS 4th ed., Section 20.2): the fewest hops
 * between interchange stations on a simplified Kuala Lumpur rail map.
 *
 * Graph convention (same as the Python version): vertices are numbered in order of first
 * appearance in the edge file; each adjacency list is in file order. d[v] = -1 means infinity.
 *
 * Run: javac BreadthFirstSearch.java && java BreadthFirstSearch ../data/kl_rail.csv
 */
public final class BreadthFirstSearch {
    static final int WHITE = 0, GRAY = 1, BLACK = 2;

    /** Undirected graph with named vertices. */
    public static final class Graph {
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
            adj.get(v).add(u);
        }
    }

    public static final class Result {
        public final int[] d, pi;
        Result(int[] d, int[] pi) { this.d = d; this.pi = pi; }
    }

    private BreadthFirstSearch() { }

    /** CLRS BFS(G, s). */
    public static Result bfs(List<List<Integer>> adj, int s) {
        int n = adj.size();
        int[] color = new int[n], d = new int[n], pi = new int[n];
        Arrays.fill(d, -1);
        Arrays.fill(pi, -1);
        color[s] = GRAY;
        d[s] = 0;
        ArrayDeque<Integer> q = new ArrayDeque<>();
        q.addLast(s);                                   // CLRS: ENQUEUE(Q, s)
        while (!q.isEmpty()) {
            int u = q.pollFirst();                      // CLRS: u = DEQUEUE(Q)
            for (int v : adj.get(u)) {
                if (color[v] == WHITE) {                // discovered for the first time
                    color[v] = GRAY;
                    d[v] = d[u] + 1;
                    pi[v] = u;
                    q.addLast(v);                       // CLRS: ENQUEUE(Q, v)
                }
            }
            color[u] = BLACK;
        }
        return new Result(d, pi);
    }

    /** CLRS PRINT-PATH(G, s, v), returning the vertices; null if no path exists. */
    public static List<Integer> printPath(int[] pi, int s, int v) {
        if (v == s) return new ArrayList<>(List.of(s));
        if (pi[v] == -1) return null;
        List<Integer> p = printPath(pi, s, pi[v]);
        if (p != null) p.add(v);
        return p;
    }

    static Graph load(Path csv) throws IOException {
        Graph g = new Graph();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",");
            g.addEdge(f[0], f[1]);
        }
        return g;
    }

    public static void main(String[] args) throws IOException {
        Graph g = load(Path.of(args.length > 0 ? args[0] : "../data/kl_rail.csv"));
        int s = g.names.indexOf("SEN");
        Result r = bfs(g.adj, s);
        List<String> parts = new ArrayList<>();
        for (int v = 0; v < g.names.size(); v++) parts.add(g.names.get(v) + " " + r.d[v]);
        System.out.println("Hops from SEN: " + String.join(", ", parts));
        for (String target : new String[] { "TTW", "TRX" }) {
            List<Integer> p = printPath(r.pi, s, g.names.indexOf(target));
            List<String> route = new ArrayList<>();
            for (int x : p) route.add(g.names.get(x));
            System.out.println("Route SEN -> " + target + ": " + String.join(" -> ", route) + " (" + (p.size() - 1) + " hops)");
        }
    }
}
