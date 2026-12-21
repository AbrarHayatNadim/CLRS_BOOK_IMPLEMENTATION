import java.io.IOException;
import java.math.BigInteger;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.stream.Collectors;

/**
 * Modular linear equation solver (CLRS 4th ed., Section 31.4): all x in [0, n) with a*x = b (mod n),
 * applied to fee reconciliation and calendar questions.
 * The product x' * (b/d) can exceed 64 bits for large n, so it is computed with BigInteger.
 *
 * Run: javac ModularLinearEquations.java && java ModularLinearEquations ../data/congruences.csv
 */
public final class ModularLinearEquations {
    public record Triple(long d, long x, long y) { }
    public record Case(String name, String question, long a, long b, long n) { }
    public record Solution(long d, long xPrime, List<Long> xs) { }

    private ModularLinearEquations() { }

    /** CLRS EXTENDED-EUCLID(a, b) for a, b >= 0. */
    public static Triple extendedEuclid(long a, long b) {
        if (b == 0) return new Triple(a, 1, 0);
        Triple t = extendedEuclid(b, a % b);
        return new Triple(t.d(), t.y(), t.x() - (a / b) * t.y());
    }

    /** CLRS MODULAR-LINEAR-EQUATION-SOLVER(a, b, n); solutions in CLRS output order. */
    public static Solution solve(long a, long b, long n) {
        if (n <= 0) throw new IllegalArgumentException("modulus must be positive");
        a = Math.floorMod(a, n);
        b = Math.floorMod(b, n);
        Triple t = extendedEuclid(a, n);                       // (d, x', y') = EXTENDED-EUCLID(a, n)
        List<Long> xs = new ArrayList<>();
        if (b % t.d() != 0) return new Solution(t.d(), t.x(), xs);   // no solutions
        BigInteger N = BigInteger.valueOf(n);
        long x0 = BigInteger.valueOf(t.x()).multiply(BigInteger.valueOf(b / t.d())).mod(N).longValue(); // x'(b/d) mod n
        for (long i = 0; i < t.d(); i++)                       // for i = 0 to d - 1
            xs.add(BigInteger.valueOf(x0).add(BigInteger.valueOf(i).multiply(BigInteger.valueOf(n / t.d()))).mod(N).longValue());
        return new Solution(t.d(), t.x(), xs);
    }

    static List<Case> load(Path csv) throws IOException {
        List<Case> out = new ArrayList<>();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",");
            int k = f.length;                                  // the question has no commas, but be safe
            out.add(new Case(f[0], f[1], Long.parseLong(f[k - 3]), Long.parseLong(f[k - 2]), Long.parseLong(f[k - 1])));
        }
        return out;
    }

    static String describe(Case c, Solution s) {
        String head = c.name() + ": " + c.a() + "x = " + c.b() + " (mod " + c.n() + "), d = gcd(" + Math.floorMod(c.a(), c.n())
                + ", " + c.n() + ") = " + s.d();
        if (s.xs().isEmpty()) return head + ": " + s.d() + " does not divide " + Math.floorMod(c.b(), c.n()) + ", no solutions";
        return head + ": x = " + s.xs().stream().sorted().map(String::valueOf).collect(Collectors.joining(", ")) + " (mod " + c.n() + ")";
    }

    public static void main(String[] args) throws IOException {
        List<Case> cases = load(Path.of(args.length > 0 ? args[0] : "../data/congruences.csv"));
        int total = 0;
        for (Case c : cases) {
            Solution s = solve(c.a(), c.b(), c.n());
            total += s.xs().size();
            System.out.println(describe(c, s));
        }
        System.out.println("Equations: " + cases.size() + "  solutions in total: " + total);
    }
}
