import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

/**
 * Matrix inversion via LUP decomposition (CLRS 4th ed., Section 28.2): invert a covariance matrix
 * and derive the minimum-variance portfolio w = S^-1 1 / (1^T S^-1 1).
 * Factor once (Theta(n^3)), then one LUP-SOLVE per column of the identity (Theta(n^2) each).
 *
 * Run: javac MatrixInversion.java && java MatrixInversion ../data/covariance.csv
 */
public final class MatrixInversion {
    private MatrixInversion() { }

    public static final class SingularMatrixException extends RuntimeException {
        SingularMatrixException(String m) { super(m); }
    }

    /** CLRS LUP-DECOMPOSITION in place; returns pi. */
    public static int[] lupDecomposition(double[][] A) {
        int n = A.length;
        int[] pi = new int[n];
        for (int i = 0; i < n; i++) pi[i] = i;
        for (int k = 0; k < n; k++) {
            double p = 0; int kk = k;
            for (int i = k; i < n; i++) if (Math.abs(A[i][k]) > p) { p = Math.abs(A[i][k]); kk = i; }
            if (p == 0) throw new SingularMatrixException("singular matrix: no inverse");
            int t = pi[k]; pi[k] = pi[kk]; pi[kk] = t;
            double[] r = A[k]; A[k] = A[kk]; A[kk] = r;
            for (int i = k + 1; i < n; i++) {
                A[i][k] = A[i][k] / A[k][k];
                for (int j = k + 1; j < n; j++) A[i][j] = A[i][j] - A[i][k] * A[k][j];
            }
        }
        return pi;
    }

    /** CLRS LUP-SOLVE on the packed factorisation. */
    public static double[] lupSolve(double[][] LU, int[] pi, double[] b) {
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

    /** A^-1: factor once, then solve A x = e_j for each column j. */
    public static double[][] invert(double[][] A) {
        int n = A.length;
        double[][] LU = new double[n][];
        for (int i = 0; i < n; i++) LU[i] = A[i].clone();
        int[] pi = lupDecomposition(LU);
        double[][] inv = new double[n][n];
        for (int j = 0; j < n; j++) {
            double[] e = new double[n];
            e[j] = 1.0;
            double[] x = lupSolve(LU, pi, e);
            for (int i = 0; i < n; i++) inv[i][j] = x[i];
        }
        return inv;
    }

    public static double[][] matmul(double[][] A, double[][] B) {
        double[][] C = new double[A.length][B[0].length];
        for (int i = 0; i < A.length; i++)
            for (int j = 0; j < B[0].length; j++) {
                double s = 0;
                for (int k = 0; k < B.length; k++) s += A[i][k] * B[k][j];
                C[i][j] = s;
            }
        return C;
    }

    /** Returns weights followed by the volatility as the last element. */
    public static double[] minVarianceWeights(double[][] Sinv) {
        int n = Sinv.length;
        double[] rs = new double[n];
        double total = 0;
        for (int i = 0; i < n; i++) { double t = 0; for (double v : Sinv[i]) t += v; rs[i] = t; }
        for (double v : rs) total += v;
        double[] out = new double[n + 1];
        for (int i = 0; i < n; i++) out[i] = rs[i] / total;
        out[n] = Math.sqrt(1.0 / total);
        return out;
    }

    public record Data(List<String> names, double[][] S) { }

    static Data load(Path csv) throws IOException {
        List<String> lines = new ArrayList<>();
        for (String l : Files.readAllLines(csv)) if (!l.isBlank()) lines.add(l);
        List<String> names = Arrays.asList(lines.get(0).split(",")).subList(1, lines.get(0).split(",").length);
        double[][] S = new double[lines.size() - 1][];
        for (int r = 1; r < lines.size(); r++) {
            String[] f = lines.get(r).split(",");
            S[r - 1] = new double[f.length - 1];
            for (int c = 1; c < f.length; c++) S[r - 1][c - 1] = Double.parseDouble(f[c]);
        }
        return new Data(names, S);
    }

    static String fmt(double v, int d) {
        String s = String.format("%." + d + "f", v);
        return s.equals("-0." + "0".repeat(d)) ? "0." + "0".repeat(d) : s;
    }

    public static void main(String[] args) throws IOException {
        Data d = load(Path.of(args.length > 0 ? args[0] : "../data/covariance.csv"));
        double[][] inv = invert(d.S());
        int n = inv.length;
        for (int i = 0; i < n; i++) {
            StringBuilder sb = new StringBuilder("inverse " + d.names().get(i) + ":");
            for (double v : inv[i]) sb.append(' ').append(fmt(v, 4));
            System.out.println(sb);
        }
        double[] w = minVarianceWeights(inv);
        List<String> parts = new ArrayList<>();
        for (int i = 0; i < n; i++) parts.add(d.names().get(i) + " " + fmt(100 * w[i], 2) + "%");
        System.out.println("min-variance weights: " + String.join(", ", parts));
        System.out.println("portfolio volatility: " + fmt(100 * w[n], 2) + "% a year");
    }
}
