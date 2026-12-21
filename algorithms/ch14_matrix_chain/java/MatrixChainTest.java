import java.nio.file.Path;
import java.util.Arrays;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java MatrixChainTest */
public final class MatrixChainTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    /** Minimum over every full parenthesisation of i..j, by explicit enumeration of the top split. */
    static long bruteForce(int[] p, int i, int j) {
        if (i == j) return 0;
        long best = Long.MAX_VALUE;
        for (int k = i; k < j; k++)
            best = Math.min(best, bruteForce(p, i, k) + bruteForce(p, k + 1, j) + (long) p[i] * p[k + 1] * p[j + 1]);
        return best;
    }

    /** Cost of a parenthesisation string such as ((A1A2)A3), evaluated independently of s. */
    static long costOf(String expr, int[] p) {
        int[] pos = { 0 };
        long[] total = { 0 };
        evaluate(expr, pos, p, total);
        return total[0];
    }

    private static int[] evaluate(String e, int[] pos, int[] p, long[] total) {   // returns {rows, cols}
        if (e.charAt(pos[0]) == 'A') {
            int start = ++pos[0];
            while (pos[0] < e.length() && Character.isDigit(e.charAt(pos[0]))) pos[0]++;
            int t = Integer.parseInt(e.substring(start, pos[0])) - 1;
            return new int[] { p[t], p[t + 1] };
        }
        pos[0]++;                                    // '('
        int[] a = evaluate(e, pos, p, total), b = evaluate(e, pos, p, total);
        pos[0]++;                                    // ')'
        total[0] += (long) a[0] * a[1] * b[1];
        return new int[] { a[0], b[1] };
    }

    public static void main(String[] args) throws Exception {
        check(MatrixChain.parens(MatrixChain.order(new int[] { 4, 7 }, null).s(), 0, 0).equals("A1"), "one matrix");
        check(MatrixChain.order(new int[] { 2, 3, 4 }, null).m()[0][1] == 24, "two matrices");
        Random rng = new Random(14);
        for (int t = 0; t < 150; t++) {
            int n = 1 + rng.nextInt(7);
            int[] p = new int[n + 1];
            for (int i = 0; i <= n; i++) p[i] = 1 + rng.nextInt(30);
            MatrixChain.Result r = MatrixChain.order(p, null);
            long best = bruteForce(p, 0, n - 1);
            check(r.m()[0][n - 1] == best, "optimal t=" + t);
            check(costOf(MatrixChain.parens(r.s(), 0, n - 1), p) == best, "printed order achieves optimum t=" + t);
        }
        for (int n = 1; n <= 8; n++) {
            int[] p = new int[n + 1];
            Arrays.fill(p, 2);
            MatrixChain.Counter c = new MatrixChain.Counter();
            MatrixChain.order(p, c);
            check(c.checks == (long) (n * n * n - n) / 6, "checks n=" + n);
        }
        int[] q = { 3, 5, 2, 6, 4 };
        long[][][] mats = new long[4][][];
        for (int t = 0; t < 4; t++) {
            mats[t] = new long[q[t]][q[t + 1]];
            for (long[] row : mats[t]) for (int col = 0; col < row.length; col++) row[col] = rng.nextInt(7) - 3;
        }
        MatrixChain.Result r = MatrixChain.order(q, null);
        long[] cnt = { 0 };
        long[][] fast = MatrixChain.chainMultiply(mats, r.s(), 0, 3, cnt);
        long[][] slow = mats[0];
        for (int t = 1; t < 4; t++) slow = MatrixChain.multiply(slow, mats[t], null);
        check(Arrays.deepEquals(fast, slow) && cnt[0] == r.m()[0][3], "real product");
        int[] p = MatrixChain.load(Path.of("../data/scoring_pipeline.csv"));
        MatrixChain.Counter c = new MatrixChain.Counter();
        r = MatrixChain.order(p, c);
        check(Arrays.equals(p, new int[] { 50, 10, 40, 30, 5, 60, 20 }), "pipeline dims");
        check(r.m()[0][5] == 21500 && MatrixChain.leftToRightCost(p) == 162500, "pipeline cost");
        check(MatrixChain.parens(r.s(), 0, 5).equals("((A1(A2(A3A4)))(A5A6))") && c.checks == 35, "pipeline order");
        System.out.println("All " + passed + " checks passed.");
    }
}
