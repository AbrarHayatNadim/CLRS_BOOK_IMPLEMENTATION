import java.nio.file.Path;
import java.util.Arrays;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java MatrixMultiplyTest */
public final class MatrixMultiplyTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    static long[][] reference(long[][] a, long[][] b) {
        long[][] c = new long[a.length][b[0].length];
        for (int i = 0; i < a.length; i++)
            for (int j = 0; j < b[0].length; j++) {
                long t = 0;
                for (int k = 0; k < b.length; k++) t += a[i][k] * b[k][j];
                c[i][j] = t;
            }
        return c;
    }

    public static void main(String[] args) throws Exception {
        MatrixMultiply.Stats s0 = new MatrixMultiply.Stats();
        check(Arrays.deepEquals(MatrixMultiply.multiply(new long[][] { { 3 } }, new long[][] { { 4 } }, s0), new long[][] { { 12 } }), "1x1");
        long[][] id = { { 1, 0 }, { 0, 1 } }, m = { { 2, -3 }, { 5, 7 } };
        check(Arrays.deepEquals(MatrixMultiply.multiply(id, m, s0), m), "identity left");
        check(Arrays.deepEquals(MatrixMultiply.multiply(m, id, s0), m), "identity right");
        boolean threw = false;
        try { MatrixMultiply.multiply(new long[][] { { 1, 2 } }, new long[][] { { 1, 2 } }, s0); } catch (IllegalArgumentException e) { threw = true; }
        check(threw, "shape mismatch");
        Random rng = new Random(4);
        for (int t = 0; t < 200; t++) {
            int p = 1 + rng.nextInt(6), q = 1 + rng.nextInt(6), r = 1 + rng.nextInt(6);
            long[][] a = new long[p][q], b = new long[q][r];
            for (long[] row : a) for (int k = 0; k < q; k++) row[k] = rng.nextInt(19) - 9;
            for (long[] row : b) for (int k = 0; k < r; k++) row[k] = rng.nextInt(19) - 9;
            MatrixMultiply.Stats s = new MatrixMultiply.Stats();
            check(Arrays.deepEquals(MatrixMultiply.multiply(a, b, s), reference(a, b)), "random " + t);
            check(s.multiplications == (long) p * q * r, "count " + t);
        }
        MatrixMultiply.Table h = MatrixMultiply.load(Path.of("../data/holdings.csv"));
        MatrixMultiply.Table sh = MatrixMultiply.load(Path.of("../data/shocks.csv"));
        MatrixMultiply.Stats s = new MatrixMultiply.Stats();
        long[][] e = MatrixMultiply.multiply(h.m(), sh.m(), s);
        check(Arrays.deepEquals(e, new long[][] { { -700, -1510, -200, -2410 }, { -1100, -340, -250, -640 },
                { -840, -790, -230, -1390 }, { -780, -640, -250, -1620 } }), "stress test result");
        check(s.multiplications == 64, "stress test count");
        System.out.println("All " + passed + " checks passed.");
    }
}
