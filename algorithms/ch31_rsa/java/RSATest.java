import java.math.BigInteger;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java RSATest */
public final class RSATest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    static boolean isPrime(long n) {
        if (n < 2) return false;
        for (long k = 2; k * k <= n; k++) if (n % k == 0) return false;
        return true;
    }

    public static void main(String[] args) throws Exception {
        RSA.SplitMix64 g = new RSA.SplitMix64(0);
        check(g.nextU64() == 0xE220A8397B1DCDAFL && g.nextU64() == 0x6E789E6AA1B965F4L, "SplitMix64 reference");
        RSA.SplitMix64 h31 = new RSA.SplitMix64(31);
        check(h31.below(1000) == 770 && h31.below(1000) == 680 && h31.below(1000) == 213, "SplitMix64 = Python");
        Random rng = new Random(1);
        for (int k = 0; k < 300; k++) {
            BigInteger a = new BigInteger(70, rng), b = new BigInteger(20, rng), n = new BigInteger(70, rng).add(BigInteger.ONE);
            check(RSA.modExp(a, b, n).equals(a.modPow(b, n)), "modExp " + k);
            BigInteger[] r = RSA.extendedEuclid(a, b);
            check(a.multiply(r[1]).add(b.multiply(r[2])).equals(r[0]) && r[0].equals(a.gcd(b)), "bezout " + k);
        }
        RSA.SplitMix64 mr = new RSA.SplitMix64(7);
        for (long n = 3; n < 5000; n += 2) check((RSA.millerRabin(n, 20, mr) == 0) == isPrime(n), "MR vs trial " + n);
        for (long c : new long[] { 561, 1105, 1729, 2465, 2821, 6601, 8911 }) {
            boolean caught = false;
            for (long a = 2; a < 20; a++) caught |= RSA.witness(BigInteger.valueOf(a), BigInteger.valueOf(c));
            check(caught, "Carmichael " + c);
        }
        for (long seed = 0; seed < 40; seed++) {
            RSA.Key k = RSA.generateKeys(seed, 1000, 4000, 65537, 20);
            check(isPrime(k.p().longValue()) && isPrime(k.q().longValue()) && !k.p().equals(k.q()), "primes " + seed);
            check(k.e().multiply(k.d()).mod(k.phi()).equals(BigInteger.ONE), "e*d " + seed);
            for (RSA.Candidate c : k.tried()) check(c.prime() == isPrime(c.value()), "candidate " + c.value());
            for (long m = 0; m < 20; m++) {
                BigInteger M = BigInteger.valueOf(m * 7919 % k.n().longValue());
                check(RSA.decrypt(RSA.encrypt(M, k), k).equals(M), "round trip " + seed + "," + m);
            }
        }
        String json = Files.readString(Path.of("../data/rsa_setup.json"));
        RSA.Key k = RSA.keyFrom(json);
        check(k.p().longValue() == 2609 && k.q().longValue() == 2521 && k.d().longValue() == 4682753, "real key");
        List<Long> tried = new ArrayList<>();
        for (RSA.Candidate c : k.tried()) tried.add(c.value());
        check(tried.equals(List.of(2771L, 3213L, 2609L, 3705L, 2521L)), "candidates = Python");
        List<BigInteger> cipher = new ArrayList<>(), plain = new ArrayList<>();
        for (BigInteger m : RSA.textToBlocks("PAY RM2500")) cipher.add(RSA.encrypt(m, k));
        check(RSA.join(cipher).equals("1440075 1544685 869392 1342222 737946"), "ciphertext = Python");
        for (BigInteger c : cipher) plain.add(RSA.decrypt(c, k));
        check(RSA.blocksToText(plain).equals("PAY RM2500"), "decrypt");
        byte[] doc = Files.readAllBytes(Path.of("../data/app_update_manifest.txt"));
        BigInteger h = RSA.digest(doc, k.n()), s = RSA.sign(h, k);
        check(h.longValue() == 827004 && s.longValue() == 764277 && RSA.verify(h, s, k), "signature");
        byte[] bad = new String(doc, StandardCharsets.US_ASCII).replace("2.4.1", "2.4.2").getBytes(StandardCharsets.US_ASCII);
        check(!RSA.verify(RSA.digest(bad, k.n()), s, k), "tampered rejected");
        System.out.println("All " + passed + " checks passed.");
    }
}
