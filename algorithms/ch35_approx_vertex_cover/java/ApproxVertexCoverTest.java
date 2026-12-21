import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashSet;
import java.util.List;
import java.util.Random;
import java.util.Set;
import java.util.TreeSet;

/** Dependency-free tests. Run: javac *.java && java ApproxVertexCoverTest */
public final class ApproxVertexCoverTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    public static void main(String[] args) throws Exception {
        check(ApproxVertexCover.approxVertexCover(3, new ArrayList<>()).cover().isEmpty(), "no edges");
        List<int[]> one = List.of(new int[] { 0, 1 });
        check(ApproxVertexCover.approxVertexCover(2, one).cover().size() == 2, "single edge approx 2");
        check(ApproxVertexCover.optimalVertexCover(2, one).size() == 1, "single edge optimum 1");
        Random rng = new Random(35);
        for (int t = 0; t < 300; t++) {
            int n = 1 + rng.nextInt(9);
            double p = rng.nextDouble();
            List<int[]> edges = new ArrayList<>();
            for (int u = 0; u < n; u++) for (int v = u + 1; v < n; v++) if (rng.nextDouble() < p) edges.add(new int[] { u, v });
            Collections.shuffle(edges, rng);
            ApproxVertexCover.Result r = ApproxVertexCover.approxVertexCover(n, edges);
            TreeSet<Integer> opt = ApproxVertexCover.optimalVertexCover(n, edges);
            Set<Integer> ends = new HashSet<>();
            for (int[] e : r.picked()) { ends.add(e[0]); ends.add(e[1]); }
            check(ApproxVertexCover.isCover(edges, r.cover()), "approx is a cover t=" + t);
            check(ApproxVertexCover.isCover(edges, opt), "optimum is a cover t=" + t);
            check(ends.size() == 2 * r.picked().size(), "matching t=" + t);
            check(r.cover().size() <= 2 * opt.size(), "ratio <= 2 t=" + t);
        }
        ApproxVertexCover.Graph g = ApproxVertexCover.load(Path.of("../data/mall_corridors.csv"));
        int n = g.names().size();
        ApproxVertexCover.Result r = ApproxVertexCover.approxVertexCover(n, g.edges());
        check(ApproxVertexCover.sortedNames(g.names(), r.cover()).equals("ATM ATR ENT FDC PRK WC"), "mall approx");
        check(ApproxVertexCover.sortedNames(g.names(), ApproxVertexCover.optimalVertexCover(n, g.edges()))
                .equals("ATM CIN ENT FDC"), "mall optimum");
        check(r.picked().size() == 3, "three corridors picked");
        System.out.println("All " + passed + " checks passed.");
    }
}
