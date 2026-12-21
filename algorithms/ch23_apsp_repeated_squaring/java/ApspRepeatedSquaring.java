import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

/**
 * All-pairs shortest paths by repeated squaring (CLRS 4th ed., Section 23.1): a peak-hour
 * travel-time table between every pair of towns in the Klang Valley.
 *
 * EXTEND-SHORTEST-PATHS is a min-plus matrix product: L'[i][j] = min_k L[i][k] + W[k][j].
 * SLOW-APSP applies it n - 2 times; FASTER-APSP squares, needing ceil(lg(n - 1)) products.
 * INF = 1_000_000_000 stands for "no path" (same constant as the Python version).
 *
 * Run: javac ApspRepeatedSquaring.java && java ApspRepeatedSquaring ../data/travel_minutes.csv
 */
public final class ApspRepeatedSquaring {
    public static final long INF = 1_000_000_000L;

    public static final class Stats { public long products, steps; }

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

    private ApspRepeatedSquaring() { }

    /** a + b with INF absorbing. */
    static long add(long a, long b) { return a >= INF || b >= INF ? INF : a + b; }

    /** CLRS EXTEND-SHORTEST-PATHS(L, W, L', n). */
    public static long[][] extend(long[][] l, long[][] w, Stats s) {
        int n = l.length;
        long[][] lp = new long[n][n];
        for (int i = 0; i < n; i++)
            for (int j = 0; j < n; j++) {
                lp[i][j] = INF;                                   // CLRS: l'_ij = infinity
                for (int k = 0; k < n; k++) {
                    if (s != null) s.steps++;
                    lp[i][j] = Math.min(lp[i][j], add(l[i][k], w[k][j]));  // l'_ij = min(l'_ij, l_ik + w_kj)
                }
            }
        if (s != null) s.products++;
        return lp;
    }

    /** CLRS SLOW-APSP: L^(1) = W, L^(r) = EXTEND(L^(r-1), W) for r = 2..n-1. */
    public static long[][] slowApsp(long[][] w, Stats s) {
        long[][] l = copy(w);
        for (int r = 2; r < w.length; r++) l = extend(l, w, s);
        return l;
    }

    /** CLRS FASTER-APSP: square until paths of n - 1 edges are covered. */
    public static long[][] fasterApsp(long[][] w, Stats s) {
        long[][] l = copy(w);
        for (int r = 1; r < w.length - 1; r *= 2) l = extend(l, l, s);
        return l;
    }

    static long[][] copy(long[][] a) {
        long[][] b = new long[a.length][];
        for (int i = 0; i < a.length; i++) b[i] = a[i].clone();
        return b;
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

    static List<String> formatMatrix(List<String> names, long[][] d) {
        List<String> out = new ArrayList<>();
        StringBuilder h = new StringBuilder("     ");
        for (String v : names) h.append(String.format("%5s", v));
        out.add(h.toString());
        for (int i = 0; i < names.size(); i++) {
            StringBuilder sb = new StringBuilder(String.format("%-5s", names.get(i)));
            for (long x : d[i]) sb.append(String.format("%5s", fmt(x)));
            out.add(sb.toString());
        }
        return out;
    }

    public static void main(String[] args) throws IOException {
        Graph g = load(Path.of(args.length > 0 ? args[0] : "../data/travel_minutes.csv"));
        long[][] w = g.weightMatrix();
        int n = g.names().size();
        Stats s1 = new Stats(), s2 = new Stats();
        long[][] slow = slowApsp(w, s1), fast = fasterApsp(w, s2);
        System.out.println("Shortest peak-hour travel minutes (row = from, column = to):");
        for (String line : formatMatrix(g.names(), fast)) System.out.println(line);
        System.out.println("SLOW-APSP: " + s1.products + " products, " + s1.steps + " min-plus steps");
        System.out.println("FASTER-APSP: " + s2.products + " products, " + s2.steps + " min-plus steps");
        System.out.println("Both methods agree: " + (java.util.Arrays.deepEquals(slow, fast) ? "yes" : "no"));
        int bi = 0, bj = 0;
        for (int i = 0; i < n; i++)
            for (int j = 0; j < n; j++) if (fast[i][j] > fast[bi][bj]) { bi = i; bj = j; }
        System.out.println("Longest shortest trip: " + g.names().get(bi) + " -> " + g.names().get(bj) + " " + fmt(fast[bi][bj]) + " min");
    }
}
