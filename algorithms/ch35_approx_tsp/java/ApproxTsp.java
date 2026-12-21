import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

/**
 * APPROX-TSP-TOUR (CLRS 4th ed., Section 35.2.1): a pharmacy wholesaler's van visits every stop
 * once and returns to the depot. Distances are straight lines, so the triangle inequality holds.
 * Build an MST with MST-PRIM from the depot, list its vertices in preorder, and drive them in that
 * order. c(H) <= 2 c(T) <= 2 c(H*) (Theorem 35.2). The optimum is found by brute force.
 *
 * Tie rules match the Python version: array Prim with ties to the smaller index, preorder visits
 * children in increasing index order, distances are Math.sqrt(dx*dx + dy*dy).
 *
 * Run: javac ApproxTsp.java && java ApproxTsp ../data/delivery_stops.csv
 */
public final class ApproxTsp {
    public record Stops(List<String> codes, List<String> names, double[][] pts) {
        double[][] matrix() {
            int n = pts.length;
            double[][] c = new double[n][n];
            for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) c[i][j] = dist(pts[i], pts[j]);
            return c;
        }
    }

    public record Result(int[] tour, int[] pi) { }

    private ApproxTsp() { }

    static double dist(double[] a, double[] b) {
        double dx = a[0] - b[0], dy = a[1] - b[1];
        return Math.sqrt(dx * dx + dy * dy);
    }

    /** CLRS MST-PRIM, O(V^2) array version on a complete graph; pi[r] = -1. */
    public static int[] mstPrim(double[][] c, int r) {
        int n = c.length;
        double[] key = new double[n];
        int[] pi = new int[n];
        boolean[] inQ = new boolean[n];
        Arrays.fill(key, Double.POSITIVE_INFINITY);
        Arrays.fill(pi, -1);
        Arrays.fill(inQ, true);
        key[r] = 0;                                            // r.key = 0
        for (int it = 0; it < n; it++) {
            int u = -1;                                        // u = EXTRACT-MIN(Q)
            for (int v = 0; v < n; v++) if (inQ[v] && (u < 0 || key[v] < key[u])) u = v;
            inQ[u] = false;
            for (int v = 0; v < n; v++) {
                if (inQ[v] && c[u][v] < key[v]) { pi[v] = u; key[v] = c[u][v]; }
            }
        }
        return pi;
    }

    /** Preorder walk of the tree given by parent pointers; children in increasing index. */
    public static int[] preorder(int[] pi, int r) {
        List<List<Integer>> ch = new ArrayList<>();
        for (int i = 0; i < pi.length; i++) ch.add(new ArrayList<>());
        for (int v = 0; v < pi.length; v++) if (pi[v] >= 0) ch.get(pi[v]).add(v);
        int[] out = new int[pi.length];
        int[] k = { 0 };
        walk(r, ch, out, k);
        return out;
    }

    private static void walk(int u, List<List<Integer>> ch, int[] out, int[] k) {
        out[k[0]++] = u;
        for (int v : ch.get(u)) walk(v, ch, out, k);
    }

    /** CLRS APPROX-TSP-TOUR. */
    public static Result approxTspTour(double[][] c, int r) {
        int[] pi = mstPrim(c, r);                              // MST T rooted at r
        return new Result(preorder(pi, r), pi);                // H = preorder walk of T
    }

    public static double tourCost(double[][] c, int[] t) {
        if (t.length < 2) return 0;
        double s = 0;
        for (int i = 0; i < t.length; i++) s += c[t[i]][t[(i + 1) % t.length]];
        return s;
    }

    public static double mstCost(double[][] c, int[] pi) {
        double s = 0;
        for (int v = 0; v < pi.length; v++) if (pi[v] >= 0) s += c[v][pi[v]];
        return s;
    }

    /** Exact TSP: all orders of the other stops in lexicographic order; first best kept (as in Python). */
    public static int[] optimalTour(double[][] c, int r) {
        int n = c.length;
        int[] rest = new int[n - 1];
        for (int v = 0, k = 0; v < n; v++) if (v != r) rest[k++] = v;
        int[] best = null;
        double bestCost = Double.POSITIVE_INFINITY;
        do {
            int[] t = new int[n];
            t[0] = r;
            System.arraycopy(rest, 0, t, 1, n - 1);
            double cost = tourCost(c, t);
            if (best == null || cost < bestCost - 1e-9) { best = t; bestCost = cost; }
        } while (nextPermutation(rest));
        return best;
    }

    private static boolean nextPermutation(int[] a) {
        int i = a.length - 2;
        while (i >= 0 && a[i] >= a[i + 1]) i--;
        if (i < 0) return false;
        int j = a.length - 1;
        while (a[j] <= a[i]) j--;
        int t = a[i]; a[i] = a[j]; a[j] = t;
        for (int l = i + 1, h = a.length - 1; l < h; l++, h--) { t = a[l]; a[l] = a[h]; a[h] = t; }
        return true;
    }

    static Stops load(Path csv) throws IOException {
        List<String> lines = Files.readAllLines(csv);
        List<String> codes = new ArrayList<>(), names = new ArrayList<>();
        List<double[]> pts = new ArrayList<>();
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",");
            codes.add(f[0]);
            names.add(f[1]);
            pts.add(new double[] { Double.parseDouble(f[2]), Double.parseDouble(f[3]) });
        }
        return new Stops(codes, names, pts.toArray(new double[0][]));
    }

    static String route(List<String> codes, int[] t) {
        StringBuilder sb = new StringBuilder();
        for (int v : t) sb.append(codes.get(v)).append(" -> ");
        return sb.append(codes.get(t[0])).toString();
    }

    public static void main(String[] args) throws IOException {
        Stops st = load(Path.of(args.length > 0 ? args[0] : "../data/delivery_stops.csv"));
        double[][] c = st.matrix();
        Result r = approxTspTour(c, 0);
        int[] opt = optimalTour(c, 0);
        List<String> e = new ArrayList<>();
        for (int v = 0; v < r.pi().length; v++) if (r.pi()[v] >= 0) e.add(st.codes().get(r.pi()[v]) + "-" + st.codes().get(v));
        double h = tourCost(c, r.tour()), oc = tourCost(c, opt);
        System.out.printf("MST edges: %s (cost %.1f km)%n", String.join(", ", e), mstCost(c, r.pi()));
        System.out.printf("Approx tour: %s = %.1f km%n", route(st.codes(), r.tour()), h);
        System.out.printf("Optimal tour: %s = %.1f km%n", route(st.codes(), opt), oc);
        System.out.printf("Ratio: %.1f/%.1f = %.3f (guarantee <= 2)%n", h, oc, h / oc);
    }
}
