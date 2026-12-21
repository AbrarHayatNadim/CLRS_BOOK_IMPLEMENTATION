import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;
import java.util.PriorityQueue;

/**
 * Johnson's algorithm (CLRS 4th ed., Section 23.3): all-pairs net freight costs between Malaysian
 * hubs when some lanes pay a backhaul rebate (negative cost).
 *
 * 1. G' = G + new vertex s with 0-weight edges s -> v.  2. BELLMAN-FORD from s gives h(v).
 * 3. Reweight w'(u, v) = w + h(u) - h(v) >= 0.  4. DIJKSTRA from every u; D[u][v] = d'(u, v) - h(u) + h(v).
 * INF = 1_000_000_000 means "no path"; pi = -1 means NIL. Same iteration order as the Python version.
 *
 * Run: javac Johnson.java && java Johnson ../data/freight_lanes.csv
 */
public final class Johnson {
    public static final long INF = 1_000_000_000L;

    public record Edge(int u, int v, long w) { }

    public record Graph(List<String> names, List<Edge> edges) { }

    public static final class NegativeCycleException extends RuntimeException {
        NegativeCycleException() { super("the input graph contains a negative-weight cycle"); }
    }

    public static final class Result {
        public final long[][] d; public final int[][] pi; public final long[] h; public final long[] reweighted;
        Result(long[][] d, int[][] pi, long[] h, long[] reweighted) { this.d = d; this.pi = pi; this.h = h; this.reweighted = reweighted; }
    }

    private Johnson() { }

    /** CLRS BELLMAN-FORD(G, w, s); null if a negative cycle is reachable from s. */
    public static long[] bellmanFord(int n, List<Edge> edges, int s) {
        long[] d = new long[n];
        Arrays.fill(d, INF);
        d[s] = 0;
        for (int r = 0; r < n - 1; r++) {
            boolean changed = false;
            for (Edge e : edges)
                if (d[e.u()] < INF && d[e.u()] + e.w() < d[e.v()]) { d[e.v()] = d[e.u()] + e.w(); changed = true; }  // RELAX
            if (!changed) break;                                    // optional early exit
        }
        for (Edge e : edges) if (d[e.u()] < INF && d[e.u()] + e.w() < d[e.v()]) return null;
        return d;
    }

    /** CLRS DIJKSTRA with a binary heap ordered by (distance, vertex), lazy deletion. Returns d; fills pi. */
    static long[] dijkstra(int n, List<List<long[]>> adj, int s, int[] pi) {
        long[] d = new long[n];
        Arrays.fill(d, INF);
        Arrays.fill(pi, -1);
        boolean[] done = new boolean[n];
        d[s] = 0;
        PriorityQueue<long[]> pq = new PriorityQueue<>((a, b) -> a[0] != b[0] ? Long.compare(a[0], b[0]) : Long.compare(a[1], b[1]));
        pq.add(new long[] {0, s});
        while (!pq.isEmpty()) {
            long[] top = pq.poll();                                 // EXTRACT-MIN
            int u = (int) top[1];
            if (done[u]) continue;
            done[u] = true;
            for (long[] e : adj.get(u)) {
                int v = (int) e[0];
                if (top[0] + e[1] < d[v]) { d[v] = top[0] + e[1]; pi[v] = u; pq.add(new long[] {d[v], v}); }  // RELAX
            }
        }
        return d;
    }

    /** CLRS JOHNSON(G, w). */
    public static Result johnson(int n, List<Edge> edges) {
        List<Edge> gp = new ArrayList<>(edges);                     // G' = G + s
        for (int v = 0; v < n; v++) gp.add(new Edge(n, v, 0));
        long[] hs = bellmanFord(n + 1, gp, n);
        if (hs == null) throw new NegativeCycleException();
        long[] h = Arrays.copyOf(hs, n);
        long[] rew = new long[edges.size()];
        List<List<long[]>> adj = new ArrayList<>();
        for (int i = 0; i < n; i++) adj.add(new ArrayList<>());
        for (int k = 0; k < edges.size(); k++) {
            Edge e = edges.get(k);
            rew[k] = e.w() + h[e.u()] - h[e.v()];                   // w'(u, v) = w + h(u) - h(v)
            adj.get(e.u()).add(new long[] {e.v(), rew[k]});
        }
        long[][] d = new long[n][n];
        int[][] pi = new int[n][n];
        for (int u = 0; u < n; u++) {
            long[] dp = dijkstra(n, adj, u, pi[u]);
            for (int v = 0; v < n; v++) d[u][v] = dp[v] < INF ? dp[v] - h[u] + h[v] : INF;  // d_uv = d'(u, v) - h(u) + h(v)
        }
        return new Result(d, pi, h, rew);
    }

    /** Route u -> v read from the Dijkstra predecessor row of u; null if unreachable. */
    public static List<Integer> route(int[][] pi, int u, int v) {
        List<Integer> p = new ArrayList<>();
        if (u == v) { p.add(u); return p; }
        int x = v;
        while (x != -1 && x != u) { p.add(x); x = pi[u][x]; }
        if (x == -1) return null;
        p.add(u);
        Collections.reverse(p);
        return p;
    }

    static Graph load(Path csv) throws IOException {
        List<String> names = new ArrayList<>();
        List<String[]> raw = new ArrayList<>();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.trim().split(",");
            for (int k = 0; k < 2; k++) if (!names.contains(f[k])) names.add(f[k]);
            raw.add(f);
        }
        List<Edge> edges = new ArrayList<>();
        for (String[] f : raw) edges.add(new Edge(names.indexOf(f[0]), names.indexOf(f[1]), Long.parseLong(f[2])));
        return new Graph(names, edges);
    }

    static String fmt(long x) { return x >= INF ? "INF" : Long.toString(x); }

    static List<String> report(Graph g) {
        List<String> nm = g.names();
        int n = nm.size();
        Result r = johnson(n, g.edges());
        List<String> out = new ArrayList<>();
        List<String> hs = new ArrayList<>();
        for (int v = 0; v < n; v++) hs.add(nm.get(v) + "=" + r.h[v]);
        out.add("Potentials h(v) from Bellman-Ford: " + String.join(" ", hs));
        out.add("Reweighted lanes w' = w + h(u) - h(v):");
        for (int k = 0; k < g.edges().size(); k++) {
            Edge e = g.edges().get(k);
            out.add("  " + nm.get(e.u()) + "->" + nm.get(e.v()) + ": " + e.w() + " -> " + r.reweighted[k]);
        }
        out.add("Cheapest net cost in RM hundreds (row = from, column = to):");
        StringBuilder h = new StringBuilder("     ");
        for (String v : nm) h.append(String.format("%5s", v));
        out.add(h.toString());
        for (int i = 0; i < n; i++) {
            StringBuilder sb = new StringBuilder(String.format("%-5s", nm.get(i)));
            for (long x : r.d[i]) sb.append(String.format("%5s", fmt(x)));
            out.add(sb.toString());
        }
        int bi = -1, bj = -1;
        for (int i = 0; i < n; i++)
            for (int j = 0; j < n; j++)
                if (i != j && (bi < 0 || r.d[i][j] < r.d[bi][bj])) { bi = i; bj = j; }
        List<String> stops = new ArrayList<>();
        for (int x : route(r.pi, bi, bj)) stops.add(nm.get(x));
        out.add("Best rebate route: " + String.join(" -> ", stops) + " (" + fmt(r.d[bi][bj]) + ")");
        return out;
    }

    public static void main(String[] args) throws IOException {
        Graph g = load(Path.of(args.length > 0 ? args[0] : "../data/freight_lanes.csv"));
        for (String line : report(g)) System.out.println(line);
    }
}
