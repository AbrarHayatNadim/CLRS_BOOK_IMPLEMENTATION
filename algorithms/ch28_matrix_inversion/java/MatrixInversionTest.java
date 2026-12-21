import java.nio.file.Path;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java MatrixInversionTest */
public final class MatrixInversionTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    static boolean isIdentity(double[][] M, double tol) {
        for (int i = 0; i < M.length; i++)
            for (int j = 0; j < M.length; j++) if (Math.abs(M[i][j] - (i == j ? 1 : 0)) > tol) return false;
        return true;
    }

    static double var(double[] w, double[][] S) {
        double v = 0;
        for (int i = 0; i < S.length; i++) for (int j = 0; j < S.length; j++) v += w[i] * S[i][j] * w[j];
        return v;
    }

    public static void main(String[] args) throws Exception {
        check(MatrixInversion.invert(new double[][] { { 4 } })[0][0] == 0.25, "1x1");
        double[][] inv2 = MatrixInversion.invert(new double[][] { { 3, 1 }, { 4, 2 } });
        check(Math.abs(inv2[0][0] - 1) < 1e-12 && Math.abs(inv2[0][1] + 0.5) < 1e-12
                && Math.abs(inv2[1][0] + 2) < 1e-12 && Math.abs(inv2[1][1] - 1.5) < 1e-12, "2x2 formula");
        double[][] P = { { 0, 2 }, { 3, 1 } };
        check(isIdentity(MatrixInversion.matmul(P, MatrixInversion.invert(P)), 1e-12), "needs pivoting");
        boolean threw = false;
        try { MatrixInversion.invert(new double[][] { { 1, 2 }, { 2, 4 } }); } catch (MatrixInversion.SingularMatrixException e) { threw = true; }
        check(threw, "singular");

        Random rng = new Random(3);
        for (int n = 1; n < 8; n++)
            for (int rep = 0; rep < 15; rep++) {
                double[][] A = new double[n][n];
                for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) A[i][j] = rng.nextDouble() * 10 - 5;
                double[][] inv = MatrixInversion.invert(A);
                check(isIdentity(MatrixInversion.matmul(A, inv), 1e-8), "A inv = I, n=" + n);
                check(isIdentity(MatrixInversion.matmul(inv, A), 1e-8), "inv A = I, n=" + n);
            }

        MatrixInversion.Data d = MatrixInversion.load(Path.of("../data/covariance.csv"));
        double[][] inv = MatrixInversion.invert(d.S());
        check(isIdentity(MatrixInversion.matmul(d.S(), inv), 1e-12), "covariance inverse");
        boolean sym = true;
        for (int i = 0; i < 4; i++) for (int j = 0; j < 4; j++) sym &= Math.abs(inv[i][j] - inv[j][i]) < 1e-9;
        check(sym, "symmetric inverse");
        check(MatrixInversion.fmt(inv[1][1], 4).equals("440.1260"), "bond precision entry");
        double[] wv = MatrixInversion.minVarianceWeights(inv);
        double[] w = { wv[0], wv[1], wv[2], wv[3] };
        check(Math.abs(w[0] + w[1] + w[2] + w[3] - 1) < 1e-12, "weights sum to 1");
        check(MatrixInversion.fmt(100 * w[1], 2).equals("83.79") && MatrixInversion.fmt(100 * wv[4], 2).equals("4.40"), "weights");
        check(Math.abs(var(w, d.S()) - wv[4] * wv[4]) < 1e-12, "variance = 1 / 1'S^-1 1");
        boolean best = true;
        Random r2 = new Random(5);
        for (int k = 0; k < 2000; k++) {
            double[] x = new double[4];
            double t = 0;
            for (int i = 0; i < 4; i++) { x[i] = r2.nextDouble() * 2 - 1; t += x[i]; }
            if (Math.abs(t) < 1e-3) continue;
            for (int i = 0; i < 4; i++) x[i] /= t;
            best &= var(x, d.S()) + 1e-15 >= var(w, d.S());
        }
        check(best, "minimum variance vs random portfolios");
        System.out.println("All " + passed + " checks passed.");
    }
}
