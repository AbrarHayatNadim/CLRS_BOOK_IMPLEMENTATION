import java.math.BigInteger;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java MillerRabinTest */
public final class MillerRabinTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    static boolean isPrime(long n) {
        if (n < 2) return false;
        for (long k = 2; k * k <= n; k++) if (n % k == 0) return false;
        return true;
    }

    public static void main(String[] args) throws Exception {
        check(new MillerRabin.SplitMix64(0).nextU64() == 0xE220A8397B1DCDAFL, "SplitMix64 reference");
        check(new MillerRabin.SplitMix64(82).randint(1, 560) == 461, "SplitMix64 = Python");
        MillerRabin.SplitMix64 rng = new MillerRabin.SplitMix64(2026);
        for (long n = -3; n < 20000; n++) check(MillerRabin.isProbablePrime(n, 10, rng) == isPrime(n), "vs trial division " + n);
        long[] carmichael = { 561, 1105, 1729, 2465, 2821, 6601, 8911, 10585, 15841, 29341, 41041, 46657, 52633, 62745, 63973 };
        MillerRabin.SplitMix64 r9 = new MillerRabin.SplitMix64(9);
        for (long c : carmichael) {
            check(MillerRabin.pseudoprime(c), "Fermat fooled by " + c);
            check(!MillerRabin.millerRabin(c, 10, r9).probablyPrime(), "MR catches " + c);
        }
        for (long n = 9; n < 1500; n += 2) {
            if (isPrime(n)) continue;
            int w = 0;
            for (long a = 1; a < n; a++) if (MillerRabin.witness(a, n, null)) w++;
            check(2L * w >= n - 1, "at least half are witnesses " + n);
        }
        List<MillerRabin.WitnessRun> runs = new ArrayList<>();
        check(MillerRabin.witness(7, 561, runs) && runs.get(0).xs().equals(List.of(241L, 298L, 166L, 67L, 1L)), "CLRS 561 example");
        Random rnd = new Random(3);                      // large n: long/BigInteger switch agrees with BigInteger
        for (int k = 0; k < 300; k++) {
            long n = (Math.floorMod(rnd.nextLong(), 1L << 62)) | 1L | (1L << 40);
            check(MillerRabin.isProbablePrime(n, 20, rng) == BigInteger.valueOf(n).isProbablePrime(60), "large " + n);
        }
        String json = Files.readString(Path.of("../data/key_candidates.json"));
        MillerRabin.SplitMix64 g = new MillerRabin.SplitMix64(MillerRabin.num(json, "seed"));
        List<Long> primes = new ArrayList<>(), wits = new ArrayList<>();
        for (long n : MillerRabin.candidates(json)) {
            MillerRabin.Verdict v = MillerRabin.millerRabin(n, (int) MillerRabin.num(json, "rounds"), g);
            if (v.probablyPrime()) primes.add(n);
            wits.add(v.witness());
        }
        check(primes.equals(List.of(2609L, 7919L, 2521L)), "primes kept");
        check(wits.equals(List.of(461L, 0L, 282L, 648L, 0L, 5036L, 3617L, 0L)), "witnesses = Python");
        System.out.println("All " + passed + " checks passed.");
    }
}
