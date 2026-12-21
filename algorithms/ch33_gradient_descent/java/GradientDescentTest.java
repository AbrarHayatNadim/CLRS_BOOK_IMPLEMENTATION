import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java GradientDescentTest */
public final class GradientDescentTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    public static void main(String[] args) throws Exception {
        boolean threw = false;
        try { GradientDescent.gradientDescent(p -> new double[] { 0, 0 }, new double[] { 0, 0 }, 0.1, 0, null); } catch (IllegalArgumentException e) { threw = true; }
        check(threw, "T >= 1");
        double[] z = GradientDescent.gradientDescent(p -> new double[] { 0, 0 }, new double[] { 1.5, -2 }, 0.1, 10, null);
        check(z[0] == 1.5 && z[1] == -2 && z[2] == 1.5 && z[3] == -2, "zero gradient stays");
        double[] q = GradientDescent.gradientDescent(p -> new double[] { 2 * (p[0] - 3), 2 * (p[1] + 1) }, new double[] { 0, 0 }, 0.25, 60, null);
        check(Math.abs(q[2] - 3) < 1e-12 && Math.abs(q[3] + 1) < 1e-12, "quadratic bowl");

        Random rng = new Random(2);
        for (int rep = 0; rep < 50; rep++) {
            int m = 2 + rng.nextInt(11);
            double[] x = new double[m], y = new double[m];
            double mn = 1e9, mx = -1e9, sq = 0;
            for (int i = 0; i < m; i++) { x[i] = rng.nextDouble() * 6 - 3; y[i] = rng.nextDouble() * 10 - 5; mn = Math.min(mn, x[i]); mx = Math.max(mx, x[i]); sq += x[i] * x[i]; }
            if (mx - mn < 0.5) continue;
            double gamma = 1.0 / (2.0 * (sq / m + 1.0));
            List<Double> seq = new ArrayList<>();
            double[] r = GradientDescent.gradientDescent(p -> GradientDescent.gradient(p, x, y), new double[] { 0, 0 }, gamma, 4000,
                    (t, p, g) -> seq.add(GradientDescent.loss(p, x, y)));
            boolean mono = true;
            for (int i = 1; i < seq.size(); i++) mono &= seq.get(i) <= seq.get(i - 1) + 1e-12;
            check(mono, "loss non-increasing " + rep);
            double[] cf = GradientDescent.closedForm(x, y);
            check(Math.abs(r[2] - cf[0]) < 1e-5 && Math.abs(r[3] - cf[1]) < 1e-5, "converges to closed form " + rep);
        }

        GradientDescent.Data d = GradientDescent.load(Path.of("../data/utilisation_defaults.csv"));
        check(d.xbar() == 45.0, "mean utilisation");
        List<Double> seq = new ArrayList<>();
        double[] r = GradientDescent.gradientDescent(p -> GradientDescent.gradient(p, d.x(), d.y()), new double[] { 0, 0 },
                GradientDescent.GAMMA, GradientDescent.T, (t, p, g) -> seq.add(GradientDescent.loss(p, d.x(), d.y())));
        double[] cf = GradientDescent.closedForm(d.x(), d.y());
        check(String.format("%.6f %.6f", cf[0], cf[1]).equals("0.516667 2.575000"), "closed form");
        check(String.format("%.6f %.6f", r[2], r[3]).equals("0.516667 2.574437"), "last iterate");
        check(String.format("%.6f %.6f", r[0], r[1]).equals("0.504365 2.253195"), "average iterate");
        boolean strict = true;
        for (int i = 1; i < seq.size(); i++) strict &= seq.get(i) < seq.get(i - 1);
        check(strict, "strictly decreasing loss on the data");
        double[] far = GradientDescent.gradientDescent(p -> GradientDescent.gradient(p, d.x(), d.y()), new double[] { 0, 0 }, GradientDescent.GAMMA, 400, null);
        check(Math.abs(far[2] - cf[0]) < 1e-9 && Math.abs(far[3] - cf[1]) < 1e-9, "400 steps reach the closed form");
        System.out.println("All " + passed + " checks passed.");
    }
}
