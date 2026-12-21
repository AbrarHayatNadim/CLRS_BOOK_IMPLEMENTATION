import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.Deque;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * Shortest paths in a DAG (CLRS 4th ed., Section 22.2): the critical path (PERT) of a project to
 * launch a new e-wallet feature. Milestones are vertices, tasks are edges; the longest path from the
 * start is the critical path, found by DAG-SHORTEST-PATHS on negated durations. Theta(V + E).
 *
 * Shared conventions with the Python version: vertices numbered by first appearance in the file,
 * adjacency lists in file order, DFS started from vertices in number order.
 * d = Long.MAX_VALUE stands for infinity, pi = -1 for NIL.
 *
 * Run: javac DagShortestPaths.java && java DagShortestPaths ../data/project_tasks.csv
 */
public final class DagShortestPaths {
    public static final long INF = Long.MAX_VALUE;

    /** Edge to v with weight w. */
    public record Arc(int v, long w) { }

    /** Topological order, distances and predecessors. */
    public record Result(int[] order, long[] d, int[] pi) { }

    private DagShortestPaths() { }

    /** CLRS TOPOLOGICAL-SORT by DFS (iterative). Throws if a back edge reveals a cycle. */
    public static int[] topologicalSort(List<List<Arc>> adj) {
        int n = adj.size();
        int[] color = new int[n];                       // 0 white, 1 gray, 2 black
        List<Integer> finished = new ArrayList<>();
        for (int s = 0; s < n; s++) {
            if (color[s] != 0) continue;
            Deque<int[]> stack = new ArrayDeque<>();
            stack.push(new int[] { s, 0 });
            color[s] = 1;
            while (!stack.isEmpty()) {
                int[] top = stack.pop();
                int x = top[0], i = top[1];
                if (i < adj.get(x).size()) {
                    stack.push(new int[] { x, i + 1 });
                    int v = adj.get(x).get(i).v();
                    if (color[v] == 1) throw new IllegalArgumentException("graph has a cycle: not a DAG");
                    if (color[v] == 0) { color[v] = 1; stack.push(new int[] { v, 0 }); }
                } else {
                    color[x] = 2;
                    finished.add(x);
                }
            }
        }
        Collections.reverse(finished);                  // decreasing finish time
        return finished.stream().mapToInt(Integer::intValue).toArray();
    }

    /** CLRS: RELAX(u, v, w). */
    static boolean relax(int u, int v, long w, long[] d, int[] pi) {
        if (d[u] != INF && d[u] + w < d[v]) {
            d[v] = d[u] + w;
            pi[v] = u;
            return true;
        }
        return false;
    }

    /** CLRS DAG-SHORTEST-PATHS(G, w, s). */
    public static Result dagShortestPaths(List<List<Arc>> adj, int s) {
        int n = adj.size();
        int[] order = topologicalSort(adj);
        long[] d = new long[n];
        int[] pi = new int[n];
        Arrays.fill(d, INF);                            // INITIALIZE-SINGLE-SOURCE
        Arrays.fill(pi, -1);
        d[s] = 0;
        for (int u : order)                             // vertices in topological order
            for (Arc a : adj.get(u)) relax(u, a.v(), a.w(), d, pi);
        return new Result(order, d, pi);
    }

    public static List<Integer> pathTo(int[] pi, int v) {
        List<Integer> p = new ArrayList<>();
        for (; v != -1; v = pi[v]) p.add(v);
        Collections.reverse(p);
        return p;
    }

    // ------------------------------------------------------------- real problem
    /** Milestones, tasks as weighted arcs (file order) and task names. */
    public static final class Project {
        public final List<String> names = new ArrayList<>();
        public final List<List<Arc>> adj = new ArrayList<>();
        public final Map<String, String> tasks = new HashMap<>();

        int vertex(String name) {
            if (!names.contains(name)) { names.add(name); adj.add(new ArrayList<>()); }
            return names.indexOf(name);
        }
    }

    static Project load(Path csv) throws IOException {
        Project p = new Project();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",", 4);
            int u = p.vertex(f[0].trim()), v = p.vertex(f[1].trim());
            p.adj.get(u).add(new Arc(v, Long.parseLong(f[2].trim())));
            p.tasks.put(u + ">" + v, f[3].trim());
        }
        return p;
    }

    /** Longest path = shortest path with negated durations. Returns (order, d = -earliest, pi). */
    static Result criticalPath(Project p, String start) {
        List<List<Arc>> neg = new ArrayList<>();
        for (List<Arc> out : p.adj) {
            List<Arc> o = new ArrayList<>();
            for (Arc a : out) o.add(new Arc(a.v(), -a.w()));
            neg.add(o);
        }
        return dagShortestPaths(neg, p.names.indexOf(start));
    }

    public static void main(String[] args) throws IOException {
        Project p = load(Path.of(args.length > 0 ? args[0] : "../data/project_tasks.csv"));
        Result r = criticalPath(p, "S");
        int n = p.names.size(), tasks = 0;
        for (List<Arc> out : p.adj) tasks += out.size();
        System.out.println("Tasks: " + tasks + ", milestones: " + n);
        StringBuilder sb = new StringBuilder();
        for (int u : r.order()) sb.append(sb.length() > 0 ? " " : "").append(p.names.get(u));
        System.out.println("Topological order: " + sb);
        sb = new StringBuilder();
        for (int v = 0; v < n; v++)
            sb.append(v > 0 ? ", " : "").append(p.names.get(v)).append(' ').append(r.d()[v] == INF ? "None" : -r.d()[v]);
        System.out.println("Earliest day: " + sb);
        List<Integer> path = pathTo(r.pi(), p.names.indexOf("L"));
        sb = new StringBuilder();
        StringBuilder ts = new StringBuilder();
        for (int k = 0; k < path.size(); k++) {
            sb.append(k > 0 ? " -> " : "").append(p.names.get(path.get(k)));
            if (k > 0) ts.append(k > 1 ? ", " : "").append(p.tasks.get(path.get(k - 1) + ">" + path.get(k)));
        }
        System.out.println("Critical path: " + sb + " (" + -r.d()[path.get(path.size() - 1)] + " days)");
        System.out.println("Critical tasks: " + ts);
    }
}
