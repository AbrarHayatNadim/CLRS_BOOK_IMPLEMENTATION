import java.math.BigInteger;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java ExtendedEuclidTest */
public final class ExtendedEuclidTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    public static void main(String[] args) throws Exception {
        check(ExtendedEuclid.extendedEuclid(0, 0).equals(new ExtendedEuclid.Result(0, 1, 0)), "zero");
        check(ExtendedEuclid.extendedEuclid(99, 78).equals(new ExtendedEuclid.Result(3, -11, 14)), "CLRS Figure 31.1");
        check(ExtendedEuclid.modInverse(1, 1) == 0, "mod 1");
        try { ExtendedEuclid.modInverse(6, 9); check(false, "no inverse"); } catch (ArithmeticException ex) { check(true, "no inverse"); }
        Random rng = new Random(31);
        for (int k = 0; k < 1000; k++) {
            long a = Math.floorMod(rng.nextLong(), 1_000_000_000_000L), b = Math.floorMod(rng.nextLong(), 1_000_000_000_000L);
            ExtendedEuclid.Result r = ExtendedEuclid.extendedEuclid(a, b);
            BigInteger lhs = BigInteger.valueOf(a).multiply(BigInteger.valueOf(r.x())).add(BigInteger.valueOf(b).multiply(BigInteger.valueOf(r.y())));
            check(lhs.equals(BigInteger.valueOf(r.d())) && r.d() == BigInteger.valueOf(a).gcd(BigInteger.valueOf(b)).longValue(), "bezout " + k);
            long n = 2 + Math.floorMod(rng.nextLong(), 1_000_000_000_000L), x = 1 + Math.floorMod(rng.nextLong(), n - 1);
            BigInteger bn = BigInteger.valueOf(n), bx = BigInteger.valueOf(x);
            if (bx.gcd(bn).equals(BigInteger.ONE)) check(ExtendedEuclid.modInverse(x, n) == bx.modInverse(bn).longValue(), "inverse " + k);
        }
        for (long n = 2; n < 40; n++)
            for (long a = 0; a < n; a++) {
                long brute = -1;
                for (long x = n - 1; x >= 0; x--) if (a * x % n == 1) brute = x;
                long got;
                try { got = ExtendedEuclid.modInverse(a, n); } catch (ArithmeticException ex) { got = -1; }
                check(got == brute, "brute " + a + " mod " + n);
            }
        String json = Files.readString(Path.of("../data/toy_rsa_key.json"));
        long p = ExtendedEuclid.field(json, "p"), q = ExtendedEuclid.field(json, "q"), e = ExtendedEuclid.field(json, "e");
        long phi = (p - 1) * (q - 1), n = p * q;
        check(ExtendedEuclid.extendedEuclid(e, phi).equals(new ExtendedEuclid.Result(1, -367, 2)), "toy key triple");
        long d = ExtendedEuclid.modInverse(e, phi);
        check(d == 2753, "toy key d");
        BigInteger N = BigInteger.valueOf(n);
        for (long m : new long[] { 0, 1, 65, 1234, n - 1 })
            check(BigInteger.valueOf(m).modPow(BigInteger.valueOf(e), N).modPow(BigInteger.valueOf(d), N).longValue() == m, "round trip " + m);
        System.out.println("All " + passed + " checks passed.");
    }
}
