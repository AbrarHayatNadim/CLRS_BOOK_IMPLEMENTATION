import java.nio.file.Path;
import java.util.Arrays;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java KMeansTest */
public final class KMeansTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    public static void main(String[] args) throws Exception {
        boolean threw = false;
        try { KMeans.kMeans(new double[][] { { 0, 0 } }, 2, 100); } catch (IllegalArgumentException e) { threw = true; }
        check(threw, "k > n rejected");
        KMeans.Result r = KMeans.kMeans(new double[][] { { 0, 0 }, { 2, 0 }, { 1, 3 } }, 1, 100);
        check(Math.abs(r.centers[0][0] - 1) < 1e-12 && Math.abs(r.centers[0][1] - 1) < 1e-12, "k = 1 gives the mean");
        check(KMeans.kMeans(new double[][] { { 0, 0 }, { 5, 1 }, { 2, 7 } }, 3, 100).objective == 0, "k = n");
        r = KMeans.kMeans(new double[][] { { 1, 1 }, { 1, 1 }, { 4, 4 }, { 4, 4 } }, 2, 100);
        check(Arrays.equals(r.assign, new int[] { 1, 1, 0, 0 }) && r.objective == 0, "duplicates and empty cluster");

        Random rng = new Random(9);
        for (int rep = 0; rep < 200; rep++) {
            int n = 1 + rng.nextInt(25), k = 1 + rng.nextInt(n);
            double[][] pts = new double[n][];
            for (int i = 0; i < n; i++) pts[i] = new double[] { rng.nextDouble() * 10, rng.nextDouble() * 10 };
            KMeans.Result res = KMeans.kMeans(pts, k, 100);
            boolean mono = true;
            for (int i = 1; i < res.history.size(); i++) mono &= res.history.get(i) <= res.history.get(i - 1) + 1e-9;
            boolean fixed = true;
            for (int i = 0; i < n; i++)
                for (double[] c : res.centers) fixed &= KMeans.sqdist(pts[i], res.centers[res.assign[i]]) <= KMeans.sqdist(pts[i], c) + 1e-12;
            check(mono, "objective non-increasing " + rep);
            check(fixed, "every point at a nearest center " + rep);
        }

        KMeans.Data d = KMeans.load(Path.of("../data/customers.csv"));
        r = KMeans.kMeans(d.pts(), 3, 100);
        check(r.iterations == 3, "iterations");
        String hist = String.join(" ", r.history.stream().map(v -> String.format("%.4f", v)).toList());
        check(hist.equals("46.3300 18.3559 4.8550"), "objective history");
        check(Arrays.equals(r.assign, new int[] { 0, 0, 2, 1, 2, 0, 1, 2, 0, 1, 2, 1 }), "segments");
        check(String.format("%.4f %.4f", r.centers[1][0], r.centers[1][1]).equals("1.8500 4.1250"), "traveller center");
        System.out.println("All " + passed + " checks passed.");
    }
}
