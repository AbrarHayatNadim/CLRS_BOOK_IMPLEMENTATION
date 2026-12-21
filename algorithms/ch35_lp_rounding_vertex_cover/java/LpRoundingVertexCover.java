import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.TreeSet;

/**
 * APPROX-MIN-WEIGHT-VC (CLRS 4th ed., Section 35.4): choose junctions for pipeline monitoring
 * stations so every segment is watched, at low total cost. Solve the LP relaxation exactly, then
 * keep every junction with x >= 1/2: w(C) <= 2 z*_LP <= 2 w(C*) (Theorem 35.7).
 *
 * The LP is solved through its dual (maximise the sum of edge prices y subject to each vertex's
 * prices summing to at most its weight) with CLRS SIMPLEX / PIVOT in exact rational arithmetic and
 * Bland's smallest-index rule, exactly as in the Python version. x(v) = -c(slack of v) (CLRS 29.91).
 *
 * Run: javac LpRoundingVertexCover.java && java LpRoundingVertexCover ../data/junctions.csv ../data/pipe_segments.csv
 */
public final class LpRoundingVertexCover {
    /** Exact fraction num/den with den > 0, in lowest terms. */
    public record Frac(long num, long den) implements Comparable<Frac> {
        public static final Frac ZERO = new Frac(0, 1), ONE = new Frac(1, 1), HALF = new Frac(1, 2);
        public Frac {
            if (den == 0) throw new ArithmeticException("zero denominator");
            if (den < 0) { num = -num; den = -den; }
            long g = gcd(Math.abs(num), den);
            if (g > 1) { num /= g; den /= g; }
        }
        static long gcd(long a, long b) { while (b != 0) { long t = a % b; a = b; b = t; } return a == 0 ? 1 : a; }
        public static Frac of(long v) { return new Frac(v, 1); }
        public Frac add(Frac o) { return new Frac(Math.addExact(Math.multiplyExact(num, o.den), Math.multiplyExact(o.num, den)), Math.multiplyExact(den, o.den)); }
        public Frac sub(Frac o) { return add(o.neg()); }
        public Frac mul(Frac o) { return new Frac(Math.multiplyExact(num, o.num), Math.multiplyExact(den, o.den)); }
        public Frac div(Frac o) { return new Frac(Math.multiplyExact(num, o.den), Math.multiplyExact(den, o.num)); }
        public Frac neg() { return new Frac(-num, den); }
        public int signum() { return Long.signum(num); }
        public int compareTo(Frac o) { return sub(o).signum(); }
        public double value() { return (double) num / den; }
        @Override public String toString() { return den == 1 ? Long.toString(num) : num + "/" + den; }
    }

    public record LpResult(Frac[] x, Frac[] y, Frac value, int pivots) { }

    public record Network(List<String> names, int[] weights, List<int[]> edges) { }

    private LpRoundingVertexCover() { }

    /** CLRS SIMPLEX for max c.y s.t. A y <= b, y >= 0, b >= 0. Returns {y, cFull, value, pivots}. */
    static Object[] simplexMax(long[][] amat, long[] bvec, long[] cvec) {
        int m = amat.length, n = cvec.length, t = n + m;
        Frac[][] a = new Frac[t][t];
        Frac[] b = new Frac[t], c = new Frac[t];
        boolean[] basic = new boolean[t];
        for (int i = 0; i < t; i++) { b[i] = Frac.ZERO; c[i] = Frac.ZERO; for (int j = 0; j < t; j++) a[i][j] = Frac.ZERO; }
        for (int i = 0; i < m; i++) {
            basic[n + i] = true;
            b[n + i] = Frac.of(bvec[i]);
            for (int j = 0; j < n; j++) a[n + i][j] = Frac.of(amat[i][j]);
        }
        for (int j = 0; j < n; j++) c[j] = Frac.of(cvec[j]);
        Frac v = Frac.ZERO;
        int pivots = 0;
        while (true) {
            int e = -1;
            for (int j = 0; j < t; j++) if (!basic[j] && c[j].signum() > 0) { e = j; break; }   // Bland: smallest index
            if (e < 0) break;
            int l = -1;
            Frac best = null;
            for (int i = 0; i < t; i++) {                                                     // minimum-ratio test
                if (basic[i] && a[i][e].signum() > 0) {
                    Frac r = b[i].div(a[i][e]);
                    if (best == null || r.compareTo(best) < 0) { best = r; l = i; }
                }
            }
            if (l < 0) throw new ArithmeticException("unbounded");
            v = pivot(a, b, c, basic, v, l, e);
            pivots++;
        }
        Frac[] y = new Frac[n];
        for (int j = 0; j < n; j++) y[j] = basic[j] ? b[j] : Frac.ZERO;
        Frac[] full = new Frac[t];
        for (int j = 0; j < t; j++) full[j] = basic[j] ? Frac.ZERO : c[j];
        return new Object[] { y, full, v, pivots };
    }

    /** CLRS PIVOT on full arrays: x_e enters, x_l leaves. Returns the new objective constant v. */
    static Frac pivot(Frac[][] a, Frac[] b, Frac[] c, boolean[] basic, Frac v, int l, int e) {
        int t = b.length;
        Frac[] rowE = new Frac[t];
        for (int j = 0; j < t; j++) rowE[j] = Frac.ZERO;
        Frac be = b[l].div(a[l][e]);
        for (int j = 0; j < t; j++) if (!basic[j] && j != e) rowE[j] = a[l][j].div(a[l][e]);
        rowE[l] = Frac.ONE.div(a[l][e]);
        for (int i = 0; i < t; i++) {
            if (!basic[i] || i == l) continue;
            Frac aie = a[i][e];
            b[i] = b[i].sub(aie.mul(be));
            for (int j = 0; j < t; j++) if (!basic[j] && j != e) a[i][j] = a[i][j].sub(aie.mul(rowE[j]));
            a[i][l] = aie.neg().mul(rowE[l]);
            a[i][e] = Frac.ZERO;
        }
        Frac nv = v.add(c[e].mul(be));
        Frac ce = c[e];
        for (int j = 0; j < t; j++) if (!basic[j] && j != e) c[j] = c[j].sub(ce.mul(rowE[j]));
        c[l] = ce.neg().mul(rowE[l]);
        c[e] = Frac.ZERO;
        for (int j = 0; j < t; j++) { a[l][j] = Frac.ZERO; a[e][j] = rowE[j]; }
        b[l] = Frac.ZERO;
        b[e] = be;
        basic[l] = false;
        basic[e] = true;
        return nv;
    }

    /** Optimal fractional vertex cover and edge prices, both exact. */
    public static LpResult solveVcLp(int n, List<int[]> edges, int[] w) {
        int m = edges.size();
        if (m == 0) {
            Frac[] x = new Frac[n];
            java.util.Arrays.fill(x, Frac.ZERO);
            return new LpResult(x, new Frac[0], Frac.ZERO, 0);
        }
        long[][] amat = new long[n][m];
        long[] bvec = new long[n], cvec = new long[m];
        for (int v = 0; v < n; v++) {
            bvec[v] = w[v];
            for (int k = 0; k < m; k++) amat[v][k] = (edges.get(k)[0] == v || edges.get(k)[1] == v) ? 1 : 0;
        }
        java.util.Arrays.fill(cvec, 1);
        Object[] r = simplexMax(amat, bvec, cvec);
        Frac[] full = (Frac[]) r[1];
        Frac[] x = new Frac[n];
        for (int v = 0; v < n; v++) x[v] = full[m + v].neg();     // CLRS (29.91)
        return new LpResult(x, (Frac[]) r[0], (Frac) r[2], (Integer) r[3]);
    }

    /** CLRS APPROX-MIN-WEIGHT-VC. */
    public static TreeSet<Integer> approxMinWeightVc(LpResult lp) {
        TreeSet<Integer> c = new TreeSet<>();
        for (int v = 0; v < lp.x().length; v++) if (lp.x()[v].compareTo(Frac.HALF) >= 0) c.add(v);
        return c;
    }

    public static boolean isCover(List<int[]> edges, java.util.Set<Integer> c) {
        for (int[] e : edges) if (!c.contains(e[0]) && !c.contains(e[1])) return false;
        return true;
    }

    /** Exact minimum-weight cover over all subsets; ties to the lowest bitmask (as in Python). */
    public static TreeSet<Integer> optimalWeightedCover(int n, List<int[]> edges, int[] w) {
        int best = -1;
        long bestW = Long.MAX_VALUE;
        for (int mask = 0; mask < (1 << n); mask++) {
            boolean ok = true;
            for (int[] e : edges) if ((mask >> e[0] & 1) == 0 && (mask >> e[1] & 1) == 0) { ok = false; break; }
            if (!ok) continue;
            long cost = 0;
            for (int i = 0; i < n; i++) if ((mask >> i & 1) == 1) cost += w[i];
            if (cost < bestW) { bestW = cost; best = mask; }
        }
        TreeSet<Integer> out = new TreeSet<>();
        for (int i = 0; i < n; i++) if ((best >> i & 1) == 1) out.add(i);
        return out;
    }

    public static int weight(java.util.Set<Integer> c, int[] w) {
        int s = 0;
        for (int v : c) s += w[v];
        return s;
    }

    static Network load(Path junctions, Path segments) throws IOException {
        List<String> names = new ArrayList<>();
        List<Integer> ws = new ArrayList<>();
        List<String> lines = Files.readAllLines(junctions);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",");
            names.add(f[0]);
            ws.add(Integer.parseInt(f[2]));
        }
        List<int[]> edges = new ArrayList<>();
        lines = Files.readAllLines(segments);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",");
            edges.add(new int[] { names.indexOf(f[0]), names.indexOf(f[1]) });
        }
        return new Network(names, ws.stream().mapToInt(Integer::intValue).toArray(), edges);
    }

    static String names(List<String> names, TreeSet<Integer> set) {
        List<String> out = new ArrayList<>();
        for (int v : set) out.add(names.get(v));
        out.sort(null);
        return String.join(" ", out);
    }

    static String g(double d) { return d == Math.rint(d) ? Long.toString((long) d) : Double.toString(d); }

    public static void main(String[] args) throws IOException {
        Network net = load(Path.of(args.length > 0 ? args[0] : "../data/junctions.csv"),
                Path.of(args.length > 1 ? args[1] : "../data/pipe_segments.csv"));
        int n = net.names().size();
        LpResult lp = solveVcLp(n, net.edges(), net.weights());
        TreeSet<Integer> c = approxMinWeightVc(lp);
        TreeSet<Integer> opt = optimalWeightedCover(n, net.edges(), net.weights());
        int wc = weight(c, net.weights()), wo = weight(opt, net.weights());
        List<String> xs = new ArrayList<>();
        for (int v = 0; v < n; v++) xs.add(net.names().get(v) + "=" + lp.x()[v]);
        System.out.println("LP solution x: " + String.join(" ", xs) + " (z*_LP = " + g(lp.value().value()) + ", " + lp.pivots() + " pivots)");
        System.out.println("Rounded cover (x >= 1/2): " + names(net.names(), c) + " cost RM " + wc + "k");
        System.out.println("Optimum: " + names(net.names(), opt) + " cost RM " + wo + "k");
        System.out.printf("Ratio: %d/%d = %.3f (guarantee <= 2; LP bound %d/%s = %.3f)%n", wc, wo, (double) wc / wo,
                wc, g(lp.value().value()), wc / lp.value().value());
    }
}
