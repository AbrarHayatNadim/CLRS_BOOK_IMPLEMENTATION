import java.math.BigInteger;
import java.nio.file.Path;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java EuclidTest */
public final class EuclidTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    public static void main(String[] args) throws Exception {
        check(Euclid.gcd(0, 0) == 0, "gcd(0,0)");
        check(Euclid.gcd(7, 0) == 7 && Euclid.gcd(0, 9) == 9, "zero argument");
        check(Euclid.gcd(30, 21) == 3, "CLRS example");
        Random rng = new Random(31);
        for (int k = 0; k < 500; k++) {
            long a = Math.floorMod(rng.nextLong(), 1_000_000_000_000L), b = Math.floorMod(rng.nextLong(), 1_000_000_000_000L);
            check(Euclid.gcd(a, b) == BigInteger.valueOf(a).gcd(BigInteger.valueOf(b)).longValueExact(), "random " + k);
        }
        for (long a = 0; a < 40; a++)
            for (long b = 0; b < 40; b++) {
                long brute = 0;
                for (long d = 1; d <= Math.max(a, b); d++) if (a % d == 0 && b % d == 0) brute = d;
                check(Euclid.gcd(a, b) == brute, "brute " + a + "," + b);
            }
        long f0 = 1, f1 = 2;                       // F(2), F(3)
        for (int k = 2; k < 40; k++) {
            Euclid.Stats s = new Euclid.Stats();
            Euclid.euclid(f1, f0, s);
            check(s.mods == k - 1, "Fibonacci worst case k=" + k);
            long t = f0 + f1; f0 = f1; f1 = t;
        }
        List<Euclid.Stream> st = Euclid.load(Path.of("../data/payment_cycles.csv"));
        Euclid.Stats s = new Euclid.Stats();
        long L = st.get(0).days();
        for (Euclid.Stream x : st.subList(1, st.size())) L = Euclid.lcm(L, x.days(), s);
        check(L == 2730, "payment cycle");
        check(s.calls == 12 && s.mods == 9, "payment counts");
        System.out.println("All " + passed + " checks passed.");
    }
}
