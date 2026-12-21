import java.nio.file.Path;
import java.util.Arrays;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java RodCuttingTest */
public final class RodCuttingTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    /** Best revenue over all 2^(n-1) ways to cut (each gap cut or not). */
    static int bruteForce(int[] p, int n) {
        if (n == 0) return 0;
        int best = 0;
        for (int mask = 0; mask < (1 << (n - 1)); mask++) {
            int total = 0, run = 1;
            for (int g = 0; g < n - 1; g++) {
                if ((mask >> g & 1) == 1) { total += p[run - 1]; run = 1; } else run++;
            }
            best = Math.max(best, total + p[run - 1]);
        }
        return best;
    }

    public static void main(String[] args) throws Exception {
        check(RodCutting.bottomUpCutRod(new int[0], 0) == 0, "empty");
        check(RodCutting.solution(RodCutting.extendedBottomUpCutRod(new int[] { 5 }, 1, null).s(), 1).equals(List.of(1)), "one");
        Random rng = new Random(14);
        for (int t = 0; t < 300; t++) {
            int n = 1 + rng.nextInt(10);
            int[] p = new int[n];
            for (int i = 0; i < n; i++) p[i] = rng.nextInt(31);
            int want = bruteForce(p, n);
            RodCutting.Result res = RodCutting.extendedBottomUpCutRod(p, n, null);
            int sum = 0, rev = 0;
            for (int x : RodCutting.solution(res.s(), n)) { sum += x; rev += p[x - 1]; }
            check(RodCutting.cutRod(p, n, null) == want && RodCutting.memoizedCutRod(p, n, null) == want
                    && RodCutting.bottomUpCutRod(p, n) == want && res.r()[n] == want, "optimal t=" + t);
            check(sum == n && rev == want, "reconstruction t=" + t);
        }
        int[] p10 = { 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 };
        RodCutting.Counter c = new RodCutting.Counter();
        RodCutting.cutRod(p10, 10, c);
        check(c.calls == 1024, "2^n calls");
        c = new RodCutting.Counter();
        RodCutting.memoizedCutRod(p10, 10, c);
        check(c.calls == 56, "memoized calls");
        int[] p = RodCutting.load(Path.of("../data/steel_bar_prices.csv"));
        c = new RodCutting.Counter();
        RodCutting.Result res = RodCutting.extendedBottomUpCutRod(p, 8, c);
        check(Arrays.equals(res.r(), new int[] { 0, 8, 22, 36, 44, 58, 72, 80, 94 }), "steel r");
        check(Arrays.equals(res.s(), new int[] { 0, 1, 2, 3, 1, 2, 3, 1, 2 }), "steel s");
        check(RodCutting.solution(res.s(), 8).equals(List.of(2, 3, 3)) && c.checks == 36, "steel cuts");
        System.out.println("All " + passed + " checks passed.");
    }
}
