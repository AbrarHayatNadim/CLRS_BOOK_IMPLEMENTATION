import java.nio.file.Path;
import java.util.Arrays;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java MatrixMultiplyRecursiveTest */
public final class MatrixMultiplyRecursiveTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    static long[][] reference(long[][] a, long[][] b) {
        int n = a.length;
        long[][] c = new long[n][n];
        for (int i = 0; i < n; i++)
            for (int j = 0; j < n; j++)
                for (int k = 0; k < n; k++) c[i][j] += a[i][k] * b[k][j];
        return c;
    }

    public static void main(String[] args) throws Exception {
        MatrixMultiplyRecursive.Stats s0 = new MatrixMultiplyRecursive.Stats();
        check(MatrixMultiplyRecursive.multiply(new long[0][0], new long[0][0], s0).length == 0, "empty");
        check(Arrays.deepEquals(MatrixMultiplyRecursive.multiply(new long[][] { { 3 } }, new long[][] { { -4 } }, s0), new long[][] { { -12 } }), "1x1");
        long[][] c = { { 1, 1 }, { 1, 1 } };
        MatrixMultiplyRecursive.recurse(new long[][] { { 1, 2 }, { 3, 4 } }, new long[][] { { 5, 6 }, { 7, 8 } }, c, 2, 0, 0, 0, 0, 0, 0, s0, 0);
        check(Arrays.deepEquals(c, new long[][] { { 20, 23 }, { 44, 51 } }), "C = C + A*B");
        Random rng = new Random(5);
        for (int n = 1; n < 10; n++)
            for (int t = 0; t < 15; t++) {
                long[][] a = new long[n][n], b = new long[n][n];
                for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) { a[i][j] = rng.nextInt(19) - 9; b[i][j] = rng.nextInt(19) - 9; }
                check(Arrays.deepEquals(MatrixMultiplyRecursive.multiply(a, b, new MatrixMultiplyRecursive.Stats()), reference(a, b)), "random n=" + n);
            }
        int[][] cases = { { 1, 1, 0 }, { 2, 9, 1 }, { 4, 73, 2 }, { 8, 585, 3 } };
        for (int[] cs : cases) {
            int n = cs[0];
            long[][] a = new long[n][n];
            for (long[] row : a) Arrays.fill(row, 1);
            MatrixMultiplyRecursive.Stats s = new MatrixMultiplyRecursive.Stats();
            MatrixMultiplyRecursive.multiply(a, a, s);
            check(s.multiplications == (long) n * n * n && s.calls == cs[1] && s.maxDepth == cs[2], "counts n=" + n);
        }
        MatrixMultiplyRecursive.Table o = MatrixMultiplyRecursive.load(Path.of("../data/orders.csv"));
        MatrixMultiplyRecursive.Table r = MatrixMultiplyRecursive.load(Path.of("../data/recipes.csv"));
        MatrixMultiplyRecursive.Stats s = new MatrixMultiplyRecursive.Stats();
        long[][] need = MatrixMultiplyRecursive.multiply(o.m(), r.m(), s);
        check(Arrays.deepEquals(need, new long[][] { { 80, 80, 95, 160 }, { 70, 80, 85, 135 }, { 40, 115, 95, 80 }, { 60, 65, 75, 120 } }), "kitchen result");
        check(s.multiplications == 64 && s.calls == 73 && s.maxDepth == 2, "kitchen counts");
        System.out.println("All " + passed + " checks passed.");
    }
}
