import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.LinkedList;
import java.util.List;

/**
 * Topological sort (CLRS 4th ed., Section 20.4): order a bank's nightly ETL jobs so that
 * every job runs after the jobs it depends on. DFS; each vertex is put on the front of a
 * linked list when it finishes. A back edge means a cycle and throws IllegalStateException.
 *
 * Graph convention (same as the Python version): vertices are numbered in order of first
 * appearance in the edge file, DFS's outer loop uses that order, adjacency lists are in file order.
 *
 * Run: javac TopologicalSort.java && java TopologicalSort ../data/etl_jobs.csv
 */
public final class TopologicalSort {
    static final int WHITE = 0, GRAY = 1, BLACK = 2;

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

    public static final class Result {
        public final LinkedList<Integer> order = new LinkedList<>();
        public final int[] d, f;
        Result(int n) { d = new int[n]; f = new int[n]; }
    }

    private final List<List<Integer>> adj;
    private final int[] color;
    private final Result res;
    private int time = 0;

    private TopologicalSort(List<List<Integer>> adj) {
        this.adj = adj;
        color = new int[adj.size()];
        res = new Result(adj.size());
    }

    /** CLRS TOPOLOGICAL-SORT(G). Throws IllegalStateException if G has a cycle. */
    public static Result sort(List<List<Integer>> adj) {
        TopologicalSort t = new TopologicalSort(adj);
        for (int u = 0; u < adj.size(); u++) if (t.color[u] == WHITE) t.visit(u);
        return t.res;
    }

    /** CLRS DFS-VISIT(G, u). */
    private void visit(int u) {
        res.d[u] = ++time;
        color[u] = GRAY;
        for (int v : adj.get(u)) {
            if (color[v] == WHITE) visit(v);
            else if (color[v] == GRAY) throw new IllegalStateException("cycle through vertices " + v + " and " + u);
        }
        color[u] = BLACK;
        res.f[u] = ++time;
        res.order.addFirst(u);                           // insert u onto the front of the list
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
        Digraph g = load(Path.of(args.length > 0 ? args[0] : "../data/etl_jobs.csv"));
        Result r = sort(g.adj);
        List<String> order = new ArrayList<>(), fin = new ArrayList<>();
        for (int v : r.order) order.add(g.names.get(v));
        for (int v = 0; v < g.names.size(); v++) fin.add(g.names.get(v) + " " + r.f[v]);
        System.out.println("Run order: " + String.join(", ", order));
        System.out.println("Finish times: " + String.join(", ", fin));
    }
}
