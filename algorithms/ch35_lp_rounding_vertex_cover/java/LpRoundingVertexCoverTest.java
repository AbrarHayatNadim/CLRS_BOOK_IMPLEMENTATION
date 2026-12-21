import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Random;
import java.util.TreeSet;

/** Dependency-free tests. Run: javac *.java && java LpRoundingVertexCoverTest */
public final class LpRoundingVertexCoverTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }
    private static final LpRoundingVertexCover.Frac HALF = LpRoundingVertexCover.Frac.HALF;

    /** Independent LP optimum: best x in {0, 1/2, 1}^n (vertex-cover LPs have half-integral optimal vertices). */
    static double halfIntegralOptimum(int n, List<int[]> edges, int[] w) {
        double best = Double.MAX_VALUE;
        int total = 1;
        for (int i = 0; i < n; i++) total *= 3;
        for (int code = 0; code < total; code++) {
            int[] x2 = new int[n];                       // 2x in {0, 1, 2}
            for (int i = 0, c = code; i < n; i++, c /= 3) x2[i] = c % 3;
            boolean ok = true;
            for (int[] e : edges) if (x2[e[0]] + x2[e[1]] < 2) { ok = false; break; }
            if (!ok) continue;
            double val = 0;
            for (int i = 0; i < n; i++) val += w[i] * x2[i] / 2.0;
            best = Math.min(best, val);
        }
        return edges.isEmpty() ? 0 : best;
    }

    public static void main(String[] args) throws Exception {
        Object[] r = LpRoundingVertexCover.simplexMax(new long[][] { { 1, 1, 3 }, { 2, 2, 5 }, { 4, 1, 2 } },
                new long[] { 30, 24, 36 }, new long[] { 3, 1, 2 });
        check(r[2].toString().equals("28"), "CLRS simplex example value 28");
        List<int[]> tri = List.of(new int[] { 0, 1 }, new int[] { 1, 2 }, new int[] { 0, 2 });
        LpRoundingVertexCover.LpResult t = LpRoundingVertexCover.solveVcLp(3, tri, new int[] { 1, 1, 1 });
        check(t.x()[0].equals(HALF) && t.x()[1].equals(HALF) && t.x()[2].equals(HALF), "triangle halves");
        check(LpRoundingVertexCover.approxMinWeightVc(t).size() == 3, "triangle rounds to all");
        Random rng = new Random(354);
        for (int k = 0; k < 150; k++) {
            int n = 1 + rng.nextInt(7);
            double p = rng.nextDouble();
            List<int[]> edges = new ArrayList<>();
            for (int u = 0; u < n; u++) for (int v = u + 1; v < n; v++) if (rng.nextDouble() < p) edges.add(new int[] { u, v });
            int[] w = new int[n];
            for (int i = 0; i < n; i++) w[i] = 1 + rng.nextInt(20);
            LpRoundingVertexCover.LpResult lp = LpRoundingVertexCover.solveVcLp(n, edges, w);
            TreeSet<Integer> c = LpRoundingVertexCover.approxMinWeightVc(lp);
            TreeSet<Integer> opt = LpRoundingVertexCover.optimalWeightedCover(n, edges, w);
            double z = lp.value().value();
            check(Math.abs(z - halfIntegralOptimum(n, edges, w)) < 1e-9, "LP optimum k=" + k);
            boolean feas = true;
            for (int[] e : edges) feas &= lp.x()[e[0]].add(lp.x()[e[1]]).compareTo(LpRoundingVertexCover.Frac.ONE) >= 0;
            check(feas, "x feasible k=" + k);
            check(LpRoundingVertexCover.isCover(edges, c), "rounded cover valid k=" + k);
            int wc = LpRoundingVertexCover.weight(c, w), wo = LpRoundingVertexCover.weight(opt, w);
            check(z <= wo + 1e-9 && wc <= 2 * z + 1e-9 && wc <= 2 * wo, "ratio <= 2 k=" + k);
        }
        LpRoundingVertexCover.Network net = LpRoundingVertexCover.load(Path.of("../data/junctions.csv"), Path.of("../data/pipe_segments.csv"));
        LpRoundingVertexCover.LpResult lp = LpRoundingVertexCover.solveVcLp(7, net.edges(), net.weights());
        check(lp.value().toString().equals("61/2") && lp.pivots() == 8, "pipeline LP value and pivots");
        TreeSet<Integer> c = LpRoundingVertexCover.approxMinWeightVc(lp);
        check(LpRoundingVertexCover.names(net.names(), c).equals("HOS MKT PMP RSV TPL"), "pipeline rounded cover");
        check(LpRoundingVertexCover.weight(c, net.weights()) == 57, "pipeline rounded cost");
        TreeSet<Integer> opt = LpRoundingVertexCover.optimalWeightedCover(7, net.edges(), net.weights());
        check(LpRoundingVertexCover.names(net.names(), opt).equals("MKT PMP TPL") && LpRoundingVertexCover.weight(opt, net.weights()) == 31, "pipeline optimum");
        System.out.println("All " + passed + " checks passed.");
    }
}
