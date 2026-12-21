import java.nio.file.Path;
import java.util.Arrays;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java ApproxTspTest */
public final class ApproxTspTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    public static void main(String[] args) throws Exception {
        check(Arrays.equals(ApproxTsp.preorder(new int[] { -1, 0, 0, 1, 1 }, 0), new int[] { 0, 1, 3, 4, 2 }), "preorder");
        double[][] two = { { 0, 5 }, { 5, 0 } };
        check(ApproxTsp.tourCost(two, ApproxTsp.approxTspTour(two, 0).tour()) == 10, "two stops");
        check(ApproxTsp.approxTspTour(new double[][] { { 0 } }, 0).tour().length == 1, "one stop");
        Random rng = new Random(352);
        for (int t = 0; t < 200; t++) {
            int n = 2 + rng.nextInt(7);
            double[][] p = new double[n][];
            for (int i = 0; i < n; i++) p[i] = new double[] { rng.nextInt(31), rng.nextInt(31) };
            double[][] c = new double[n][n];
            for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) c[i][j] = ApproxTsp.dist(p[i], p[j]);
            ApproxTsp.Result r = ApproxTsp.approxTspTour(c, 0);
            int[] sorted = r.tour().clone();
            Arrays.sort(sorted);
            boolean perm = true;
            for (int i = 0; i < n; i++) perm &= sorted[i] == i;
            check(perm && r.tour()[0] == 0, "tour visits each stop once t=" + t);
            double h = ApproxTsp.tourCost(c, r.tour()), oc = ApproxTsp.tourCost(c, ApproxTsp.optimalTour(c, 0));
            double mst = ApproxTsp.mstCost(c, r.pi());
            check(mst <= oc + 1e-9, "c(T) <= c(H*) t=" + t);
            check(h <= 2 * mst + 1e-9, "c(H) <= 2 c(T) t=" + t);
            check(h <= 2 * oc + 1e-9 && oc <= h + 1e-9, "ratio in [1, 2] t=" + t);
        }
        ApproxTsp.Stops st = ApproxTsp.load(Path.of("../data/delivery_stops.csv"));
        double[][] c = st.matrix();
        ApproxTsp.Result r = ApproxTsp.approxTspTour(c, 0);
        check(ApproxTsp.route(st.codes(), r.tour()).equals("DEP -> KLS -> KPG -> SBH -> CHR -> PCH -> KLG -> SRD -> DEP"), "van approx route");
        check(String.format("%.1f", ApproxTsp.tourCost(c, r.tour())).equals("101.2"), "approx km");
        int[] opt = ApproxTsp.optimalTour(c, 0);
        check(ApproxTsp.route(st.codes(), opt).equals("DEP -> PCH -> KLG -> SBH -> KPG -> KLS -> CHR -> SRD -> DEP"), "optimal route");
        check(String.format("%.1f", ApproxTsp.tourCost(c, opt)).equals("72.0"), "optimal km");
        check(String.format("%.1f", ApproxTsp.mstCost(c, r.pi())).equals("55.2"), "mst km");
        System.out.println("All " + passed + " checks passed.");
    }
}
