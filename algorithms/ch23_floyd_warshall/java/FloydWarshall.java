import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

/**
 * Floyd-Warshall with a predecessor matrix (CLRS 4th ed., Section 23.2): truck travel minutes between
 * every pair of warehouses in a Klang Valley logistics network, plus the route behind each entry.
 *
 * d_ij = min(d_ij, d_ik + d_kj) for k = 0..n-1; when d_ij improves, pi_ij = pi_kj.
 * INF = 1_000_000_000 means "no path"; pi = -1 means NIL. Same iteration order as the Python version.
 *
 * Run: javac FloydWarshall.java && java FloydWarshall ../data/warehouse_routes.csv
 */
public final class FloydWarshall {
    public static final long INF = 1_000_000_000L;

    public record Edge(int u, int v, long w) { }

    public record Graph(List<String> names, List<Edge> edges) {
        public long[][] weightMatrix() {
            int n = names.size();
            long[][] w = new long[n][n];
            for (int i = 0; i < n; i++)
                for (int j = 0; j < n; j++) w[i][j] = i == j ? 0 : INF;
            for (Edge e : edges) w[e.u()][e.v()] = Math.min(w[e.u()][e.v()], e.w());
            return w;
        }
    }

    public static final class Result {
        public final long[][] d; public final int[][] pi; public final int[] updates;
        Result(long[][] d, int[][] pi, int[] updates) { this.d = d; this.pi = pi; this.updates = updates; }
    }

    private FloydWarshall() { }

    /** CLRS FLOYD-WARSHALL(W, n) with the predecessor matrix, updated in place. */
    public static Result run(long[][] w) {
        int n = w.length;
        long[][] d = new long[n][];
        int[][] pi = new int[n][n];
        for (int i = 0; i < n; i++) {
            d[i] = w[i].clone();                                        // D^(0) = W
            for (int j = 0; j < n; j++) pi[i][j] = i != j && w[i][j] < INF ? i : -1;
        }
        int[] updates = new int[n];
        for (int k = 0; k < n; k++)                                     // CLRS: for k = 1 to n
            for (int i = 0; i < n; i++) {
                if (d[i][k] >= INF) continue;
                for (int j = 0; j < n; j++) {
                    if (d[k][j] >= INF) continue;
                    long cand = d[i][k] + d[k][j];
                    if (cand < d[i][j]) {                               // d_ij = min(d_ij, d_ik + d_kj)
                        d[i][j] = cand;
                        pi[i][j] = pi[k][j];                            // pi_ij = pi_kj
                        updates[k]++;
                    }
                }
            }
        return new Result(d, pi, updates);
    }

    public static boolean hasNegativeCycle(long[][] d) {
        for (int i = 0; i < d.length; i++) if (d[i][i] < 0) return true;
        return false;
    }

    /** CLRS PRINT-ALL-PAIRS-SHORTEST-PATH as a vertex list; null if there is no path. */
    public static List<Integer> path(int[][] pi, int i, int j) {
        if (i == j) { List<Integer> p = new ArrayList<>(); p.add(i); return p; }
        if (pi[i][j] < 0) return null;
        List<Integer> p = path(pi, i, pi[i][j]);
        if (p != null) p.add(j);
        return p;
    }

    static Graph load(Path csv) throws IOException {
        List<String> names = new ArrayList<>();
        List<String[]> raw = new ArrayList<>();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",");
            for (int k = 0; k < 2; k++) if (!names.contains(f[k])) names.add(f[k]);
            raw.add(f);
        }
        List<Edge> edges = new ArrayList<>();
        for (String[] f : raw) edges.add(new Edge(names.indexOf(f[0]), names.indexOf(f[1]), Long.parseLong(f[2].trim())));
        return new Graph(names, edges);
    }

    static String fmt(long x) { return x >= INF ? "INF" : Long.toString(x); }

    static List<String> report(Graph g) {
        Result r = run(g.weightMatrix());
        List<String> nm = g.names();
        int n = nm.size();
        List<String> out = new ArrayList<>();
        StringBuilder head = new StringBuilder("      ");
        for (String v : nm) head.append(String.format("%6s", v));
        out.add("Truck minutes (row = from, column = to):");
        out.add(head.toString());
        for (int i = 0; i < n; i++) {
            StringBuilder sb = new StringBuilder(String.format("%-6s", nm.get(i)));
            for (long x : r.d[i]) sb.append(String.format("%6s", fmt(x)));
            out.add(sb.toString());
        }
        out.add("Predecessor matrix (last stop before the column warehouse, - = NIL):");
        out.add(head.toString());
        for (int i = 0; i < n; i++) {
            StringBuilder sb = new StringBuilder(String.format("%-6s", nm.get(i)));
            for (int p : r.pi[i]) sb.append(String.format("%6s", p < 0 ? "-" : nm.get(p)));
            out.add(sb.toString());
        }
        List<String> parts = new ArrayList<>();
        for (int k = 0; k < n; k++) parts.add(nm.get(k) + "=" + r.updates[k]);
        out.add("Improvements per round k: " + String.join(", ", parts));
        out.add("Negative cycle: " + (hasNegativeCycle(r.d) ? "yes" : "no"));
        String[][] pairs = { {"PKG", "KLIA"}, {"KLIA", "SA"} };
        for (String[] pr : pairs) {
            int i = nm.indexOf(pr[0]), j = nm.indexOf(pr[1]);
            List<String> stops = new ArrayList<>();
            for (int v : path(r.pi, i, j)) stops.add(nm.get(v));
            out.add("Route " + pr[0] + " -> " + pr[1] + ": " + String.join(" -> ", stops) + " (" + fmt(r.d[i][j]) + " min)");
        }
        return out;
    }

    public static void main(String[] args) throws IOException {
        Graph g = load(Path.of(args.length > 0 ? args[0] : "../data/warehouse_routes.csv"));
        for (String line : report(g)) System.out.println(line);
    }
}
