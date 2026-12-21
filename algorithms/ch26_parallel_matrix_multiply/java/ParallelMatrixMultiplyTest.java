import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Arrays;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java ParallelMatrixMultiplyTest */
public final class ParallelMatrixMultiplyTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    static long[][] rand(Random r, int n) {
        long[][] m = new long[n][n];
        for (long[] row : m) for (int j = 0; j < n; j++) row[j] = r.nextInt(19) - 9;
        return m;
    }

    public static void main(String[] args) throws Exception {
        long[][] c = { { 5 } };
        check(Arrays.equals(ParallelMatrixMultiply.pMatrixMultiply(new long[][] { { 2 } }, new long[][] { { 3 } }, c), new long[] { 1, 1 })
                && c[0][0] == 11, "1x1 accumulates");
        boolean threw = false;
        try { ParallelMatrixMultiply.pMatrixMultiplyRecursive(new long[3][3], new long[3][3], new long[3][3]); }
        catch (IllegalArgumentException e) { threw = true; }
        check(threw, "recursive needs power of 2");
        Random r = new Random(7);
        for (int n = 1; n <= 12; n++) {
            long[][] a = rand(r, n), b = rand(r, n), out = new long[n][n];
            long[] k = ParallelMatrixMultiply.pMatrixMultiply(a, b, out);
            check(Arrays.deepEquals(out, ParallelMatrixMultiply.multiply(a, b)), "loop product n=" + n);
            check(Arrays.equals(k, ParallelMatrixMultiply.loopCost(n)), "loop cost n=" + n);
        }
        for (int n = 1; n <= 32; n *= 2) {
            long[][] a = rand(r, n), b = rand(r, n), out = new long[n][n];
            long[] k = ParallelMatrixMultiply.pMatrixMultiplyRecursive(a, b, out);
            check(Arrays.deepEquals(out, ParallelMatrixMultiply.multiply(a, b)), "recursive product n=" + n);
            check(Arrays.equals(k, ParallelMatrixMultiply.recursiveCost(n)), "recursive cost n=" + n);
        }
        for (long n = 2; n <= 1024; n *= 2) {
            long[] f = ParallelMatrixMultiply.recursiveCost(n), h = ParallelMatrixMultiply.recursiveCost(n / 2);
            long lg = 63 - Long.numberOfLeadingZeros(n);
            check(f[0] == 8 * h[0] + 4 * n * n + 5 && f[1] == h[1] + 4 * lg + 5, "recurrence n=" + n);
        }
        check(ParallelMatrixMultiply.loopCost(64)[1] < ParallelMatrixMultiply.recursiveCost(64)[1]
                && ParallelMatrixMultiply.loopCost(256)[1] > ParallelMatrixMultiply.recursiveCost(256)[1], "span crossover");
        String json = Files.readString(Path.of("../data/portfolio_risk.json"));
        long[][] s = ParallelMatrixMultiply.matrix(json, "covariance"), w = ParallelMatrixMultiply.matrix(json, "weights");
        long[][] out = new long[4][4];
        long[] k = ParallelMatrixMultiply.pMatrixMultiplyRecursive(s, w, out);
        check(Arrays.equals(out[0], new long[] { 5620, 13450, 21280, 12700 }) && Arrays.equals(out[3], new long[] { 3770, 3610, 3450, 6275 }), "Sigma*W");
        check(k[0] == 301 && k[1] == 23, "recursive cost on data");
        check(Arrays.equals(ParallelMatrixMultiply.variances(w, out), new long[] { 299200, 714200, 1568400, 782500 }), "variances");
        System.out.println("All " + passed + " checks passed.");
    }
}
