import java.nio.file.Path;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java LupDecompositionTest */
public final class LupDecompositionTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    static double[] matvec(double[][] A, double[] x) {
        double[] r = new double[A.length];
        for (int i = 0; i < A.length; i++) for (int j = 0; j < x.length; j++) r[i] += A[i][j] * x[j];
        return r;
    }

    static boolean close(double[] a, double[] b, double tol) {
        for (int i = 0; i < a.length; i++) if (Math.abs(a[i] - b[i]) > tol * Math.max(1, Math.abs(b[i]))) return false;
        return true;
    }

    public static void main(String[] args) throws Exception {
        check(close(LupDecomposition.solve(new double[][] { { 4 } }, new double[] { 10 }), new double[] { 2.5 }, 1e-12), "1x1");
        double[][] A3 = { { 1, 2, 0 }, { 3, 4, 4 }, { 5, 6, 3 } };
        double[] b3 = { 3, 7, 8 };
        check(close(matvec(A3, LupDecomposition.solve(A3, b3)), b3, 1e-9), "3x3 example");

        double[][] A4 = { { 2, 3, 1, 5 }, { 6, 13, 5, 19 }, { 2, 19, 10, 23 }, { 4, 10, 11, 31 } };
        double[][][] lu = LupDecomposition.luDecomposition(A4);
        boolean exact = true;
        for (int i = 0; i < 4; i++)
            for (int j = 0; j < 4; j++) {
                double s = 0;
                for (int k = 0; k < 4; k++) s += lu[0][i][k] * lu[1][k][j];
                exact &= s == A4[i][j];
            }
        check(exact, "LU = A exactly");

        Random rng = new Random(7);
        for (int n = 1; n < 8; n++)
            for (int rep = 0; rep < 20; rep++) {
                double[][] A = new double[n][n];
                double[] xs = new double[n];
                for (int i = 0; i < n; i++) { xs[i] = rng.nextDouble() * 10 - 5; for (int j = 0; j < n; j++) A[i][j] = rng.nextDouble() * 20 - 10; }
                double[][] a = LupDecomposition.copy(A);
                int[] pi = LupDecomposition.lupDecomposition(a);
                double[][][] f = LupDecomposition.splitLu(a);
                boolean ok = true;
                for (int i = 0; i < n; i++) {
                    double[] row = new double[n];
                    for (int j = 0; j < n; j++) for (int k = 0; k < n; k++) row[j] += f[0][i][k] * f[1][k][j];
                    ok &= close(row, A[pi[i]], 1e-9);
                    for (int j = 0; j < i; j++) ok &= Math.abs(f[0][i][j]) <= 1 + 1e-12;
                }
                check(ok, "PA = LU, |l| <= 1, n=" + n);
                check(close(LupDecomposition.lupSolve(f[0], f[1], pi, matvec(A, xs)), xs, 1e-7), "solve random n=" + n);
            }

        boolean threw = false;
        try { LupDecomposition.lupDecomposition(new double[][] { { 1, 2 }, { 2, 4 } }); } catch (LupDecomposition.SingularMatrixException e) { threw = true; }
        check(threw, "singular detected");

        double[][] Z = { { 0, 1 }, { 1, 1 } };
        threw = false;
        try { LupDecomposition.luDecomposition(Z); } catch (LupDecomposition.SingularMatrixException e) { threw = true; }
        check(threw, "plain LU stops at a zero pivot");
        check(close(LupDecomposition.solve(Z, new double[] { 2, 5 }), new double[] { 3, 2 }, 1e-12), "LUP handles it");

        LupDecomposition.Data d = LupDecomposition.load(Path.of("../data/note_payoffs.csv"));
        double[][] a = LupDecomposition.copy(d.A());
        int[] pi = LupDecomposition.lupDecomposition(a);
        check(pi[0] == 3 && pi[1] == 0 && pi[2] == 2 && pi[3] == 1, "pi");
        double[][][] f = LupDecomposition.splitLu(a);
        double[] b = d.notes().get("NOTE_PROTECT");
        double[] x = LupDecomposition.lupSolve(f[0], f[1], pi, b);
        check(close(matvec(d.A(), x), b, 1e-9), "portfolio pays the note");
        check(close(x, new double[] { 0.5, 12.5 / 26, 0, 0.5 }, 1e-9), "direct substitution answer");
        double price = 0;
        for (int i = 0; i < 4; i++) price += d.prices()[i] * x[i];
        check(LupDecomposition.fmt(price, 4).equals("99.5769"), "note price");
        double[] x2 = LupDecomposition.lupSolve(f[0], f[1], pi, d.notes().get("NOTE_BEAR"));
        check(close(matvec(d.A(), x2), d.notes().get("NOTE_BEAR"), 1e-9), "second note reuses LUP");
        check(LupDecomposition.fmt(x2[0], 4).equals("-0.3095") && LupDecomposition.fmt(x2[3], 4).equals("0.4524"), "bear holdings");
        System.out.println("All " + passed + " checks passed.");
    }
}
