import java.io.IOException;
import java.math.BigInteger;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * Miller-Rabin primality test (CLRS 4th ed., Section 31.8): screen random candidates for
 * cryptographic key generation, compared with the base-2 Fermat test (PSEUDOPRIME), which
 * Carmichael numbers fool. Bases come from SplitMix64, identical to the Python version.
 * Products use long when n <= 3037000499 and BigInteger above that, so any n < 2^63 works.
 *
 * Run: javac MillerRabin.java && java MillerRabin ../data/key_candidates.json
 */
public final class MillerRabin {
    /** SplitMix64: state += 0x9E3779B97F4A7C15, then two xor-shift-multiply mixing rounds. */
    public static final class SplitMix64 {
        private long state;
        public SplitMix64(long seed) { state = seed; }
        public long nextU64() {
            state += 0x9E3779B97F4A7C15L;
            long z = state;
            z = (z ^ (z >>> 30)) * 0xBF58476D1CE4E5B9L;
            z = (z ^ (z >>> 27)) * 0x94D049BB133111EBL;
            return z ^ (z >>> 31);
        }
        /** CLRS RANDOM(lo, hi), inclusive. */
        public long randint(long lo, long hi) { return lo + Long.remainderUnsigned(nextU64(), hi - lo + 1); }
    }

    /** One WITNESS call: the base, n - 1 = 2^t u, the x_i computed, and why it is (not) a witness. */
    public record WitnessRun(long a, int t, long u, List<Long> xs, boolean isWitness, String reason) { }

    public record Verdict(long n, boolean probablyPrime, int roundsUsed, long witness, List<WitnessRun> runs) { }

    static final long LONG_SAFE_MODULUS = 3_037_000_499L;

    private MillerRabin() { }

    static long mulMod(long a, long b, long n) {
        if (n <= LONG_SAFE_MODULUS) return a * b % n;
        return BigInteger.valueOf(a).multiply(BigInteger.valueOf(b)).mod(BigInteger.valueOf(n)).longValue();
    }

    /** CLRS MODULAR-EXPONENTIATION, left to right over the bits of b (a, b >= 0, n >= 1). */
    public static long modExp(long a, long b, long n) {
        long d = 1;
        a = Math.floorMod(a, n);
        for (int i = 63 - Long.numberOfLeadingZeros(b); i >= 0; i--) {
            d = mulMod(d, d, n);
            if (((b >>> i) & 1) == 1) d = mulMod(d, a, n);
        }
        return d % n;
    }

    /** CLRS PSEUDOPRIME(n): true ("prime") if 2^(n-1) = 1 (mod n). */
    public static boolean pseudoprime(long n) { return modExp(2, n - 1, n) == 1; }

    /** CLRS WITNESS(a, n) for odd n > 2; details appended to runs if it is not null. */
    public static boolean witness(long a, long n, List<WitnessRun> runs) {
        int t = 0;
        long u = n - 1;
        while (u % 2 == 0) { u /= 2; t++; }
        long x = modExp(a, u, n);
        List<Long> xs = new ArrayList<>(List.of(x));
        Boolean result = null;
        String reason = "";
        for (int i = 1; i <= t; i++) {
            long xn = mulMod(x, x, n);
            xs.add(xn);
            if (xn == 1 && x != 1 && x != n - 1) { result = true; reason = "sqrt"; break; }
            x = xn;
        }
        if (result == null) {
            result = xs.get(xs.size() - 1) != 1;
            reason = result ? "fermat" : "";
        }
        if (runs != null) runs.add(new WitnessRun(a, t, u, xs, result, reason));
        return result;
    }

    /** CLRS MILLER-RABIN(n, s) for odd n > 2. */
    public static Verdict millerRabin(long n, int s, SplitMix64 rng) {
        List<WitnessRun> runs = new ArrayList<>();
        for (int j = 1; j <= s; j++) {
            long a = rng.randint(1, n - 1);
            if (witness(a, n, runs)) return new Verdict(n, false, j, a, runs);
        }
        return new Verdict(n, true, s, 0, runs);
    }

    public static boolean isProbablePrime(long n, int s, SplitMix64 rng) {
        if (n < 2) return false;
        if (n < 4) return true;
        if (n % 2 == 0) return false;
        return millerRabin(n, s, rng).probablyPrime();
    }

    static String describe(Verdict v) {
        if (v.probablyPrime()) return "prime (passed " + v.roundsUsed() + " rounds)";
        WitnessRun r = v.runs().get(v.runs().size() - 1);
        String how = r.reason().equals("sqrt") ? "non-trivial square root of 1" : "Fermat test fails";
        return "composite (witness a = " + v.witness() + " in round " + v.roundsUsed() + ": " + how + ")";
    }

    static long num(String json, String name) {
        Matcher m = Pattern.compile("\"" + name + "\"\\s*:\\s*(-?\\d+)").matcher(json);
        if (!m.find()) throw new IllegalArgumentException("missing " + name);
        return Long.parseLong(m.group(1));
    }

    static List<Long> candidates(String json) {
        Matcher m = Pattern.compile("\"candidates\"\\s*:\\s*\\[([^\\]]*)\\]").matcher(json);
        if (!m.find()) throw new IllegalArgumentException("missing candidates");
        List<Long> out = new ArrayList<>();
        for (String f : m.group(1).split(",")) if (!f.isBlank()) out.add(Long.parseLong(f.trim()));
        return out;
    }

    public static void main(String[] args) throws IOException {
        String json = Files.readString(Path.of(args.length > 0 ? args[0] : "../data/key_candidates.json"));
        SplitMix64 rng = new SplitMix64(num(json, "seed"));
        int rounds = (int) num(json, "rounds");
        int fooled = 0;
        List<String> primes = new ArrayList<>();
        for (long n : candidates(json)) {
            boolean f = pseudoprime(n);
            Verdict v = millerRabin(n, rounds, rng);
            if (f && !v.probablyPrime()) fooled++;
            if (v.probablyPrime()) primes.add(String.valueOf(n));
            System.out.println(n + ": Fermat base 2 says " + (f ? "prime" : "composite") + "; Miller-Rabin: " + describe(v));
        }
        System.out.println("Primes kept for keys: " + String.join(", ", primes));
        System.out.println("Composites that fooled the Fermat test but not Miller-Rabin: " + fooled);
    }
}
