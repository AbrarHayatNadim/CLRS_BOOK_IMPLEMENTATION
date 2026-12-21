import java.io.IOException;
import java.math.BigDecimal;
import java.math.RoundingMode;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * P-MATRIX-MULTIPLY and P-MATRIX-MULTIPLY-RECURSIVE (CLRS 4th ed., Section 26.2): compute C = C + A*B
 * (here covariance matrix times portfolio weights) and return the exact work and span of the
 * computation DAG under the unit-cost model documented in the Python module:
 * scalar op = 1; parallel for over m iterations adds m - 1 work and ceil(lg m) span; the 8-way spawn adds 7 work, 3 span.
 *
 * Run: javac ParallelMatrixMultiply.java && java ParallelMatrixMultiply ../data/portfolio_risk.json
 */
public final class ParallelMatrixMultiply {
    private ParallelMatrixMultiply() { }

    static int ceilLg(long m) { return m > 1 ? 64 - Long.numberOfLeadingZeros(m - 1) : 0; }

    /** Cost {work, span} of a parallel for whose iterations have the given costs. */
    static long[] parFor(List<long[]> costs) {
        if (costs.isEmpty()) return new long[] { 0, 0 };
        long w = 0, s = 0;
        for (long[] c : costs) { w += c[0]; s = Math.max(s, c[1]); }
        return new long[] { w + costs.size() - 1, ceilLg(costs.size()) + s };
    }

    /** CLRS P-MATRIX-MULTIPLY: C = C + A*B. Returns {work, span}. */
    public static long[] pMatrixMultiply(long[][] a, long[][] b, long[][] c) {
        int n = a.length;
        List<long[]> rows = new ArrayList<>();
        for (int i = 0; i < n; i++) {                         // CLRS: parallel for i
            List<long[]> cells = new ArrayList<>();
            for (int j = 0; j < n; j++) {                     // CLRS: parallel for j
                for (int k = 0; k < n; k++) c[i][j] += a[i][k] * b[k][j];   // serial for k
                cells.add(new long[] { n, n });
            }
            rows.add(parFor(cells));
        }
        return parFor(rows);
    }

    static long[] squareLoop(int n) {
        List<long[]> rows = new ArrayList<>();
        for (int i = 0; i < n; i++) {
            List<long[]> cells = new ArrayList<>();
            for (int j = 0; j < n; j++) cells.add(new long[] { 1, 1 });
            rows.add(parFor(cells));
        }
        return parFor(rows);
    }

    public static long[] pMatrixMultiplyRecursive(long[][] a, long[][] b, long[][] c) {
        int n = a.length;
        if (n == 0 || (n & (n - 1)) != 0) throw new IllegalArgumentException("n must be a power of 2");
        return rec(a, b, c, n, 0, 0, 0, 0, 0, 0);
    }

    /** CLRS P-MATRIX-MULTIPLY-RECURSIVE on n x n blocks with top-left corners (ar,ac), (br,bc), (cr,cc). */
    static long[] rec(long[][] a, long[][] b, long[][] c, int n, int ar, int ac, int br, int bc, int cr, int cc) {
        if (n == 1) { c[cr][cc] += a[ar][ac] * b[br][bc]; return new long[] { 1, 1 }; }
        long[][] d = new long[n][n];                         // CLRS: new D, zeroed by a parallel for
        long[] init = squareLoop(n);
        int h = n / 2;
        long w = 0, s = 0;
        for (int t = 0; t < 2; t++) {                         // spawn 4 products into C, 4 into D
            long[][] target = t == 0 ? c : d;
            int tr = t == 0 ? cr : 0, tc = t == 0 ? cc : 0, kk = t;
            for (int i = 0; i < 2; i++)
                for (int j = 0; j < 2; j++) {
                    long[] p = rec(a, b, target, h, ar + i * h, ac + kk * h, br + kk * h, bc + j * h, tr + i * h, tc + j * h);
                    w += p[0]; s = Math.max(s, p[1]);
                }
        }
        long[] spawn = { w + 7, 3 + s };                     // 8-way fork, sync
        for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) c[cr + i][cc + j] += d[i][j];   // parallel for add
        long[] add = squareLoop(n);
        return new long[] { init[0] + spawn[0] + add[0], init[1] + spawn[1] + add[1] };
    }

    public static long[] loopCost(long n) { return new long[] { n * n * n + n * n - 1, n + 2L * ceilLg(n) }; }

    public static long[] recursiveCost(long n) {
        long L = 63 - Long.numberOfLeadingZeros(n);
        return new long[] { (40 * n * n * n - 28 * n * n - 5) / 7, 1 + 2 * L * (L + 1) + 5 * L };
    }

    public static long[][] multiply(long[][] a, long[][] b) {
        int n = a.length;
        long[][] c = new long[n][n];
        for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) for (int k = 0; k < n; k++) c[i][j] += a[i][k] * b[k][j];
        return c;
    }

    // ------------------------------------------------------------------ tiny JSON helpers
    static String arrayText(String json, String key) {
        int i = json.indexOf("\"" + key + "\"");
        int start = json.indexOf('[', i), depth = 0;
        for (int k = start; k < json.length(); k++) {
            if (json.charAt(k) == '[') depth++;
            if (json.charAt(k) == ']' && --depth == 0) return json.substring(start, k + 1);
        }
        throw new IllegalArgumentException("bad array " + key);
    }

    static long[] numbers(String s) {
        List<Long> out = new ArrayList<>();
        Matcher m = Pattern.compile("-?\\d+").matcher(s);
        while (m.find()) out.add(Long.parseLong(m.group()));
        return out.stream().mapToLong(Long::longValue).toArray();
    }

    static long[][] matrix(String json, String key) {
        String[] rows = arrayText(json, key).substring(1).split("\\]");
        List<long[]> out = new ArrayList<>();
        for (String r : rows) { long[] v = numbers(r); if (v.length > 0) out.add(v); }
        return out.toArray(new long[0][]);
    }

    static List<String> strings(String json, String key) {
        List<String> out = new ArrayList<>();
        Matcher m = Pattern.compile("\"([^\"]*)\"").matcher(arrayText(json, key));
        while (m.find()) out.add(m.group(1));
        return out;
    }

    static String fmt(double x, int d) { return new BigDecimal(x).setScale(d, RoundingMode.HALF_EVEN).toPlainString(); }

    public static long[] variances(long[][] w, long[][] c) {
        long[] v = new long[w[0].length];
        for (int j = 0; j < v.length; j++) for (int i = 0; i < w.length; i++) v[j] += w[i][j] * c[i][j];
        return v;
    }

    public static void main(String[] args) throws IOException {
        String json = Files.readString(Path.of(args.length > 0 ? args[0] : "../data/portfolio_risk.json"));
        long[][] s = matrix(json, "covariance"), w = matrix(json, "weights");
        int n = s.length;
        long[][] c1 = new long[n][n], c2 = new long[n][n];
        long[] k1 = pMatrixMultiply(s, w, c1), k2 = pMatrixMultiplyRecursive(s, w, c2);
        if (!java.util.Arrays.deepEquals(c1, c2)) throw new IllegalStateException("versions disagree");
        StringBuilder sb = new StringBuilder("Sigma * W = ");
        for (int i = 0; i < n; i++) {
            if (i > 0) sb.append("; ");
            for (int j = 0; j < n; j++) sb.append(j > 0 ? " " : "").append(c1[i][j]);
        }
        System.out.println(sb);
        List<String> names = strings(json, "portfolios");
        long[] v = variances(w, c1);
        for (int j = 0; j < v.length; j++)
            System.out.println(names.get(j) + ": variance " + fmt(v[j] / 10000.0, 2) + " %^2, volatility "
                    + fmt(Math.sqrt(v[j] / 10000.0), 2) + "%");
        System.out.println("n = " + n + ": P-MATRIX-MULTIPLY work " + k1[0] + ", span " + k1[1]
                + "; P-MATRIX-MULTIPLY-RECURSIVE work " + k2[0] + ", span " + k2[1]);
        for (long m : numbers(arrayText(json, "scaling_sizes"))) {
            long[] l = loopCost(m), r = recursiveCost(m);
            System.out.println(String.format("n = %4d: loops span %5d parallelism %14s | recursive span %4d parallelism %14s",
                    m, l[1], fmt((double) l[0] / l[1], 1), r[1], fmt((double) r[0] / r[1], 1)));
        }
    }
}
