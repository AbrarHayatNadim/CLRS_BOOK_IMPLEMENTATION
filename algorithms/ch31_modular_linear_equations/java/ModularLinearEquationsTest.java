import java.math.BigInteger;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java ModularLinearEquationsTest */
public final class ModularLinearEquationsTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    static List<Long> brute(long a, long b, long n) {
        List<Long> out = new ArrayList<>();
        for (long x = 0; x < n; x++) if (Math.floorMod(a * x - b, n) == 0) out.add(x);
        return out;
    }

    static List<Long> sorted(List<Long> xs) { List<Long> c = new ArrayList<>(xs); c.sort(null); return c; }

    public static void main(String[] args) throws Exception {
        check(ModularLinearEquations.solve(14, 30, 100).xs().equals(List.of(95L, 45L)), "CLRS example order");
        check(ModularLinearEquations.solve(0, 0, 5).xs().equals(List.of(0L, 1L, 2L, 3L, 4L)), "all x");
        check(ModularLinearEquations.solve(0, 3, 5).xs().isEmpty(), "none");
        check(ModularLinearEquations.solve(-3, 4, 7).xs().equals(brute(-3, 4, 7)), "negative a");
        for (long n = 1; n <= 30; n++)
            for (long a = 0; a < n; a++)
                for (long b = 0; b < n; b++)
                    check(sorted(ModularLinearEquations.solve(a, b, n).xs()).equals(brute(a, b, n)), "brute " + a + "," + b + "," + n);
        Random rng = new Random(31);
        long[] gs = { 1, 2, 3, 4, 6, 12 };
        for (int k = 0; k < 300; k++) {
            long n = 1 + Math.floorMod(rng.nextLong(), 1_000_000_000_000_000L), g = gs[rng.nextInt(gs.length)];
            long a = Math.floorMod(rng.nextLong(), n) / g * g, b = Math.floorMod(rng.nextLong(), n) / g * g;
            long d = BigInteger.valueOf(a).gcd(BigInteger.valueOf(n)).longValue();
            if (d > 1000) continue;
            ModularLinearEquations.Solution s = ModularLinearEquations.solve(a, b, n);
            check(s.d() == d, "gcd " + k);
            if (b % d == 0) {
                check(s.xs().size() == d, "count " + k);
                for (long x : s.xs())
                    check(BigInteger.valueOf(a).multiply(BigInteger.valueOf(x)).subtract(BigInteger.valueOf(b)).mod(BigInteger.valueOf(n)).signum() == 0, "solves " + k);
            } else check(s.xs().isEmpty(), "unsolvable " + k);
        }
        List<ModularLinearEquations.Case> cases = ModularLinearEquations.load(Path.of("../data/congruences.csv"));
        List<List<Long>> got = new ArrayList<>();
        for (ModularLinearEquations.Case c : cases) got.add(sorted(ModularLinearEquations.solve(c.a(), c.b(), c.n()).xs()));
        check(got.equals(List.of(List.of(45L, 95L), List.of(1L, 4L, 7L, 10L), List.of(), List.of(6L))), "real cases");
        System.out.println("All " + passed + " checks passed.");
    }
}
