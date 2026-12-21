import java.nio.file.Path;
import java.util.Arrays;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java StrassenTest */
public final class StrassenTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    static long[][] reference(long[][] a, long[][] b) {
        int n = a.length;
        long[][] c = new long[n][n];
        for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) for (int k = 0; k < n; k++) c[i][j] += a[i][k] * b[k][j];
        return c;
    }

    public static void main(String[] args) throws Exception {
        check(Strassen.multiply(new long[0][0], new long[0][0], new Strassen.Stats()).length == 0, "empty");
        check(Arrays.deepEquals(Strassen.multiply(new long[][] { { 3 } }, new long[][] { { -4 } }, new Strassen.Stats()), new long[][] { { -12 } }), "1x1");
        check(Arrays.deepEquals(Strassen.multiply(new long[][] { { 1, 2 }, { 3, 4 } }, new long[][] { { 5, 6 }, { 7, 8 } }, new Strassen.Stats()),
                new long[][] { { 19, 22 }, { 43, 50 } }), "2x2");
        boolean threw = false;
        try { Strassen.multiply(new long[][] { { 1, 2 } }, new long[][] { { 1 }, { 2 } }, new Strassen.Stats()); } catch (IllegalArgumentException e) { threw = true; }
        check(threw, "shape mismatch");
        Random rng = new Random(6);
        for (int n = 1; n < 12; n++)
            for (int t = 0; t < 10; t++) {
                long[][] a = new long[n][n], b = new long[n][n];
                for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) { a[i][j] = rng.nextInt(41) - 20; b[i][j] = rng.nextInt(41) - 20; }
                check(Arrays.deepEquals(Strassen.multiply(a, b, new Strassen.Stats()), reference(a, b)), "random n=" + n);
            }
        long[][] cases = { { 1, 1, 0 }, { 2, 7, 18 }, { 4, 49, 198 }, { 8, 343, 1674 } };
        for (long[] cs : cases) {
            int n = (int) cs[0];
            long[][] a = new long[n][n];
            for (long[] row : a) Arrays.fill(row, 1);
            Strassen.Stats s = new Strassen.Stats();
            Strassen.multiply(a, a, s);
            check(s.multiplications == cs[1] && s.additions == cs[2], "counts n=" + n);
        }
        Strassen.Table a = Strassen.load(Path.of("../data/origin_to_hub.csv"));
        Strassen.Table b = Strassen.load(Path.of("../data/hub_to_dest.csv"));
        Strassen.Stats s = new Strassen.Stats();
        long[][] c = Strassen.multiply(a.m(), b.m(), s);
        check(Arrays.deepEquals(c, new long[][] { { 15, 23, 30, 31 }, { 8, 12, 13, 14 }, { 4, 5, 8, 10 }, { 4, 6, 10, 7 } }), "itineraries");
        check(Arrays.deepEquals(c, reference(a.m(), b.m())), "itineraries vs reference");
        check(s.multiplications == 49 && s.additions == 198 && s.calls == 57, "itinerary counts");
        System.out.println("All " + passed + " checks passed.");
    }
}
