import java.nio.file.Path;
import java.util.Arrays;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java HungarianTest */
public final class HungarianTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    static long brute(long[][] c, int row, boolean[] used) {
        if (row == c.length) return 0;
        long best = Long.MAX_VALUE;
        for (int r = 0; r < c.length; r++)
            if (!used[r]) { used[r] = true; best = Math.min(best, c[row][r] + brute(c, row + 1, used)); used[r] = false; }
        return best;
    }

    static void checkSolution(long[][] c, Hungarian.Result res, String name) {
        int n = c.length;
        boolean[] seen = new boolean[n];
        boolean perfect = true, feasible = true;
        for (int r : res.mateL()) { perfect &= r >= 0 && !seen[r]; if (r >= 0) seen[r] = true; }
        for (int l = 0; l < n; l++) for (int r = 0; r < n; r++) feasible &= res.yl()[l] + res.yr()[r] <= c[l][r];
        check(perfect, "perfect " + name);
        check(feasible, "feasible labels " + name);
        check(res.total() == Arrays.stream(res.yl()).sum() + Arrays.stream(res.yr()).sum(), "duality " + name);
        check(res.total() == brute(c, 0, new boolean[n]), "optimal vs brute force " + name);
    }

    public static void main(String[] args) throws Exception {
        check(Hungarian.solve(new long[0][]).total() == 0, "empty");
        check(Hungarian.solve(new long[][] { { 7 } }).total() == 7, "one");
        checkSolution(new long[][] { { 5, 5 }, { 5, 5 } }, Hungarian.solve(new long[][] { { 5, 5 }, { 5, 5 } }), "ties");
        long[][] neg = { { 0, -3 }, { -4, 2 } };
        checkSolution(neg, Hungarian.solve(neg), "negative");

        Random rng = new Random(12);
        for (int trial = 0; trial < 400; trial++) {
            int n = 1 + rng.nextInt(7);
            int hi = new int[] { 3, 10, 100 }[rng.nextInt(3)];
            long[][] c = new long[n][n];
            for (long[] row : c) for (int j = 0; j < n; j++) row[j] = rng.nextInt(hi + 1);
            checkSolution(c, Hungarian.solve(c), "trial " + trial);
        }

        Hungarian.Instance in = Hungarian.load(Path.of("../data/travel_cost.csv"));
        Hungarian.Result res = Hungarian.solve(in.cost());
        checkSolution(in.cost(), res, "travel data");
        check(res.total() == 390, "travel cost 390");
        check(Arrays.equals(res.mateL(), new int[] { 4, 0, 1, 3, 2 }), "assignment");
        check(res.relabels() == 3, "three relabels");
        System.out.println("All " + passed + " checks passed.");
    }
}
