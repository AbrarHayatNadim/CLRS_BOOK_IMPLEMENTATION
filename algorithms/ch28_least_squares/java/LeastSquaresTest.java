import java.nio.file.Path;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java LeastSquaresTest */
public final class LeastSquaresTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    public static void main(String[] args) throws Exception {
        boolean threw = false;
        try { LeastSquares.leastSquares(new double[] { 1, 2 }, new double[] { 1, 2 }, 2); } catch (IllegalArgumentException e) { threw = true; }
        check(threw, "too few points");
        threw = false;
        try { LeastSquares.leastSquares(new double[] { 2, 2, 2 }, new double[] { 1, 2, 3 }, 1); } catch (IllegalArgumentException e) { threw = true; }
        check(threw, "dependent columns");

        Random rng = new Random(11);
        for (int m = 2; m < 30; m++) {
            double[] ts = new double[m], ys = new double[m];
            double tb = 0, yb = 0;
            for (int i = 0; i < m; i++) { ts[i] = rng.nextDouble() * 10; ys[i] = rng.nextDouble() * 10 - 5; tb += ts[i]; yb += ys[i]; }
            tb /= m; yb /= m;
            double sxy = 0, sxx = 0;
            for (int i = 0; i < m; i++) { sxy += (ts[i] - tb) * (ys[i] - yb); sxx += (ts[i] - tb) * (ts[i] - tb); }
            double[] c = LeastSquares.leastSquares(ts, ys, 1);
            check(Math.abs(c[1] - sxy / sxx) < 1e-8 && Math.abs(c[0] - (yb - sxy / sxx * tb)) < 1e-8, "closed-form line m=" + m);
        }

        double[] t6 = { 0, 1, 2, 3, 4, 5 }, y6 = new double[6];
        for (int i = 0; i < 6; i++) y6[i] = 2 - 3 * t6[i] + 0.5 * t6[i] * t6[i];
        double[] c6 = LeastSquares.leastSquares(t6, y6, 2);
        check(Math.abs(c6[0] - 2) < 1e-9 && Math.abs(c6[1] + 3) < 1e-9 && Math.abs(c6[2] - 0.5) < 1e-9, "exact quadratic");

        double[] t3 = { 1, 2, 4 }, y3 = { 3, -1, 2 };
        double[] c3 = LeastSquares.leastSquares(t3, y3, 2);
        boolean interp = true;
        for (int i = 0; i < 3; i++) interp &= Math.abs(LeastSquares.evaluate(c3, t3[i]) - y3[i]) < 1e-9;
        check(interp, "square system interpolates");

        double[][] d = LeastSquares.load(Path.of("../data/mgs_yields.csv"));
        double[] ts = d[0], ys = d[1];
        double[] quad = LeastSquares.leastSquares(ts, ys, 2), line = LeastSquares.leastSquares(ts, ys, 1);
        double[][] A = LeastSquares.designMatrix(ts, 2);
        boolean orth = true;
        for (int j = 0; j < 3; j++) {
            double s = 0;
            for (int i = 0; i < ts.length; i++) s += A[i][j] * (ys[i] - LeastSquares.evaluate(quad, ts[i]));
            orth &= Math.abs(s) < 1e-9;
        }
        check(orth, "residual orthogonal to columns");
        double best = LeastSquares.sse(quad, ts, ys);
        boolean opt = true;
        Random r2 = new Random(2);
        for (int k = 0; k < 500; k++) {
            double[] p = quad.clone();
            for (int j = 0; j < 3; j++) p[j] += r2.nextDouble() * 0.02 - 0.01;
            opt &= LeastSquares.sse(p, ts, ys) > best;
        }
        check(opt, "perturbations are worse");
        check(LeastSquares.fmt(quad[0], 6).equals("2.994105") && LeastSquares.fmt(quad[1], 6).equals("0.136330")
                && LeastSquares.fmt(quad[2], 6).equals("-0.005808"), "yield curve coefficients");
        check(LeastSquares.fmt(best, 6).equals("0.002075") && LeastSquares.fmt(LeastSquares.sse(line, ts, ys), 6).equals("0.015018"), "SSE");
        check(LeastSquares.fmt(LeastSquares.evaluate(quad, 4.0), 3).equals("3.447"), "4-year yield");
        System.out.println("All " + passed + " checks passed.");
    }
}
