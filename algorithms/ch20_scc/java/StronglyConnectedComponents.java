import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;

/**
 * Strongly connected components (CLRS 4th ed., Section 20.5): find groups of bank accounts
 * whose payments go round in circles. DFS(G) for finish times, build G^T, then DFS(G^T) in
 * decreasing finish time; each tree of the second forest is one SCC.
 *
 * Graph convention (same as the Python version): vertices are numbered in order of first
 * appearance in the edge file, the first DFS visits them in that order, adjacency lists are in
 * file order, and G^T appends u to adjT[v] scanning u = 0..n-1 and adj[u] in order.
 *
 * Run: javac StronglyConnectedComponents.java && java StronglyConnectedComponents ../data/payments.csv
 */
public final class StronglyConnectedComponents {
    public static final class Digraph {
        public final List<String> names = new ArrayList<>();
        public final List<List<Integer>> adj = new ArrayList<>();
        public final Map<Long, Long> amount = new HashMap<>();

        int vertex(String name) {
            int i = names.indexOf(name);
            if (i >= 0) return i;
            names.add(name);
            adj.add(new ArrayList<>());
            return names.size() - 1;
        }

        void addEdge(String a, String b, long amt) {
            int u = vertex(a), v = vertex(b);
            adj.get(u).add(v);
            amount.merge((long) u * 1_000_000 + v, amt, Long::sum);
        }
    }

    public static final class Result {
        public final List<List<Integer>> components = new ArrayList<>();
        public final int[] f;
        Result(int n) { f = new int[n]; }
    }

    private StronglyConnectedComponents() { }

    /** G^T: every edge reversed. */
    public static List<List<Integer>> transpose(List<List<Integer>> adj) {
        List<List<Integer>> t = new ArrayList<>();
        for (int i = 0; i < adj.size(); i++) t.add(new ArrayList<>());
        for (int u = 0; u < adj.size(); u++) for (int v : adj.get(u)) t.get(v).add(u);
        return t;
    }

    /** CLRS STRONGLY-CONNECTED-COMPONENTS(G). */
    public static Result scc(List<List<Integer>> adj) {
        int n = adj.size();
        Result r = new Result(n);
        boolean[] seen = new boolean[n];
        List<Integer> finished = new ArrayList<>();         // increasing finish time
        int[] time = { 0 };
        for (int u = 0; u < n; u++) if (!seen[u]) visit1(adj, u, seen, finished, r.f, time);   // step 1: DFS(G)
        List<List<Integer>> adjT = transpose(adj);                                            // step 2: G^T
        seen = new boolean[n];
        for (int k = n - 1; k >= 0; k--) {                                                    // step 3: decreasing f
            int u = finished.get(k);
            if (seen[u]) continue;
            List<Integer> comp = new ArrayList<>();
            visit2(adjT, u, seen, comp);
            r.components.add(comp);                                                           // step 4: tree = SCC
        }
        return r;
    }

    private static void visit1(List<List<Integer>> adj, int u, boolean[] seen, List<Integer> finished, int[] f, int[] time) {
        time[0]++;
        seen[u] = true;
        for (int v : adj.get(u)) if (!seen[v]) visit1(adj, v, seen, finished, f, time);
        f[u] = ++time[0];
        finished.add(u);
    }

    private static void visit2(List<List<Integer>> adjT, int u, boolean[] seen, List<Integer> comp) {
        seen[u] = true;
        comp.add(u);
        for (int v : adjT.get(u)) if (!seen[v]) visit2(adjT, v, seen, comp);
    }

    /** Total amount paid along edges that stay inside one component. */
    public static long internalFlow(Digraph g, List<Integer> comp) {
        Set<Integer> in = new HashSet<>(comp);
        long sum = 0;
        for (Map.Entry<Long, Long> e : g.amount.entrySet()) {
            int u = (int) (e.getKey() / 1_000_000), v = (int) (e.getKey() % 1_000_000);
            if (in.contains(u) && in.contains(v)) sum += e.getValue();
        }
        return sum;
    }

    static Digraph load(Path csv) throws IOException {
        Digraph g = new Digraph();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",");
            g.addEdge(f[0], f[1], Long.parseLong(f[2].trim()));
        }
        return g;
    }

    public static void main(String[] args) throws IOException {
        Digraph g = load(Path.of(args.length > 0 ? args[0] : "../data/payments.csv"));
        Result r = scc(g.adj);
        List<String> fin = new ArrayList<>(), comps = new ArrayList<>();
        for (int v = 0; v < g.names.size(); v++) fin.add(g.names.get(v) + " " + r.f[v]);
        for (List<Integer> c : r.components) {
            List<String> names = new ArrayList<>();
            for (int v : c) names.add(g.names.get(v));
            comps.add(String.join(",", names));
        }
        System.out.println("Finish times: " + String.join(", ", fin));
        System.out.println("Components: " + String.join(" | ", comps));
        for (List<Integer> c : r.components) {
            if (c.size() < 2) continue;
            List<String> names = new ArrayList<>();
            for (int v : c) names.add(g.names.get(v));
            names.sort(null);
            System.out.printf(Locale.US, "Circular group %s: %d accounts, RM %,d cycled%n", String.join(", ", names), c.size(), internalFlow(g, c));
        }
    }
}
