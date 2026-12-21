import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

/**
 * Least-squares approximation (CLRS 4th ed., Section 28.3): fit a yield curve y(t) = c0 + c1 t + c2 t^2
 * through MGS yields by solving the normal equations (A^T A) c = A^T y with LUP decomposition.
 *
 * Run: javac LeastSquares.java && java LeastSquares ../data/mgs_yields.csv
 */
public final class LeastSquares {
    private LeastSquares() { }

    static int[] lupDecomposition(double[][] A) {
        int n = A.length;
        int[] pi = new int[n];
        for (int i = 0; i < n; i++) pi[i] = i;
        for (int k = 0; k < n; k++) {
            double p = 0; int kk = k;
            for (int i = k; i < n; i++) if (Math.abs(A[i][k]) > p) { p = Math.abs(A[i][k]); kk = i; }
            if (p == 0) throw new IllegalArgumentException("singular normal equations: basis columns are dependent");
            int t = pi[k]; pi[k] = pi[kk]; pi[kk] = t;
            double[] r = A[k]; A[k] = A[kk]; A[kk] = r;
            for (int i = k + 1; i < n; i++) {
                A[i][k] = A[i][k] / A[k][k];
                for (int j = k + 1; j < n; j++) A[i][j] = A[i][j] - A[i][k] * A[k][j];
            }
        }
        return pi;
    }

    static double[] lupSolve(double[][] LU, int[] pi, double[] b) {
        int n = LU.length;
        double[] y = new double[n], x = new double[n];
        for (int i = 0; i < n; i++) {
            double s = b[pi[i]];
            for (int j = 0; j < i; j++) s -= LU[i][j] * y[j];
            y[i] = s;
        }
        for (int i = n - 1; i >= 0; i--) {
            double s = y[i];
            for (int j = i + 1; j < n; j++) s -= LU[i][j] * x[j];
            x[i] = s / LU[i][i];
        }
        return x;
    }

    /** A[i][j] = t_i^j. */
    public static double[][] designMatrix(double[] ts, int degree) {
        double[][] A = new double[ts.length][degree + 1];
        for (int i = 0; i < ts.length; i++) {
            double p = 1.0;
            for (int j = 0; j <= degree; j++) { A[i][j] = p; p *= ts[i]; }
        }
        return A;
    }

    /** Coefficients (lowest degree first) minimising the sum of squared residuals. */
    public static double[] leastSquares(double[] ts, double[] ys, int degree) {
        if (ts.length < degree + 1) throw new IllegalArgumentException("need at least degree + 1 points");
        double[][] A = designMatrix(ts, degree);
        int m = ts.length, n = degree + 1;
        double[][] AtA = new double[n][n];
        double[] Aty = new double[n];
        for (int j = 0; j < n; j++) {
            for (int k = 0; k < n; k++) {
                double s = 0;
                for (int i = 0; i < m; i++) s += A[i][j] * A[i][k];
                AtA[j][k] = s;
            }
            double s = 0;
            for (int i = 0; i < m; i++) s += A[i][j] * ys[i];
            Aty[j] = s;
        }
        int[] pi = lupDecomposition(AtA);
        return lupSolve(AtA, pi, Aty);
    }

    /** Horner's rule. */
    public static double evaluate(double[] c, double t) {
        double v = 0;
        for (int j = c.length - 1; j >= 0; j--) v = v * t + c[j];
        return v;
    }

    public static double sse(double[] c, double[] ts, double[] ys) {
        double s = 0;
        for (int i = 0; i < ts.length; i++) { double r = ys[i] - evaluate(c, ts[i]); s += r * r; }
        return s;
    }

    static double[][] load(Path csv) throws IOException {
        List<double[]> rows = new ArrayList<>();
        List<String> lines = Files.readAllLines(csv);
        for (String l : lines.subList(1, lines.size())) {
            if (l.isBlank()) continue;
            String[] f = l.split(",");
            rows.add(new double[] { Double.parseDouble(f[0]), Double.parseDouble(f[1]) });
        }
        double[] ts = new double[rows.size()], ys = new double[rows.size()];
        for (int i = 0; i < rows.size(); i++) { ts[i] = rows.get(i)[0]; ys[i] = rows.get(i)[1]; }
        return new double[][] { ts, ys };
    }

    static String fmt(double v, int d) {
        String s = String.format("%." + d + "f", v);
        return s.equals("-0." + "0".repeat(d)) ? "0." + "0".repeat(d) : s;
    }

    public static void main(String[] args) throws IOException {
        double[][] data = load(Path.of(args.length > 0 ? args[0] : "../data/mgs_yields.csv"));
        double[] ts = data[0], ys = data[1];
        double[] line = leastSquares(ts, ys, 1), quad = leastSquares(ts, ys, 2);
        System.out.println("line: c0 " + fmt(line[0], 6) + "  c1 " + fmt(line[1], 6) + "  SSE " + fmt(sse(line, ts, ys), 6));
        System.out.println("quadratic: c0 " + fmt(quad[0], 6) + "  c1 " + fmt(quad[1], 6) + "  c2 " + fmt(quad[2], 6)
                + "  SSE " + fmt(sse(quad, ts, ys), 6));
        List<String> parts = new ArrayList<>();
        for (double t : ts) parts.add((int) t + "y " + fmt(evaluate(quad, t), 3));
        System.out.println("fitted: " + String.join(", ", parts));
        System.out.println("interpolated: 4y " + fmt(evaluate(quad, 4.0), 3) + "%  8y " + fmt(evaluate(quad, 8.0), 3) + "%");
    }
}
