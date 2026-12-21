import java.io.IOException;
import java.math.BigInteger;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.ArrayList;
import java.util.List;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import java.util.stream.Collectors;

/**
 * RSA public-key cryptosystem (CLRS 4th ed., Section 31.7): key generation with a Miller-Rabin prime
 * search (31.8), d = e^-1 mod phi by EXTENDED-EUCLID (31.2), encryption, decryption and signing by
 * MODULAR-EXPONENTIATION (31.6). Encrypts a payment instruction and signs an app-update manifest.
 *
 * TOY KEY SIZES ARE INSECURE. Real RSA uses 2048+ bit moduli, a cryptographically secure random
 * generator, and padding: OAEP for encryption, PSS for signatures. Never use textbook RSA directly.
 * Randomness: SplitMix64, identical to the Python version, so both generate the same key.
 * Arithmetic uses BigInteger throughout so that nothing can overflow.
 *
 * Run: javac RSA.java && java RSA ../data/rsa_setup.json
 */
public final class RSA {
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
        /** Unsigned next value mod bound (bound > 0). */
        public long below(long bound) { return Long.remainderUnsigned(nextU64(), bound); }
        /** CLRS RANDOM(lo, hi), inclusive. */
        public long randint(long lo, long hi) { return lo + below(hi - lo + 1); }
    }

    public record Candidate(String which, long value, boolean prime, long witness) { }

    public record Key(BigInteger p, BigInteger q, BigInteger n, BigInteger phi, BigInteger e, BigInteger d, List<Candidate> tried) { }

    private static final BigInteger ONE = BigInteger.ONE, TWO = BigInteger.TWO;

    private RSA() { }

    /** CLRS EXTENDED-EUCLID(a, b) -> {d, x, y}. */
    public static BigInteger[] extendedEuclid(BigInteger a, BigInteger b) {
        if (b.signum() == 0) return new BigInteger[] { a, ONE, BigInteger.ZERO };
        BigInteger[] r = extendedEuclid(b, a.mod(b));
        return new BigInteger[] { r[0], r[2], r[1].subtract(a.divide(b).multiply(r[2])) };
    }

    /** MODULAR-EXPONENTIATION: square for every bit, multiply on 1 bits. */
    public static BigInteger modExp(BigInteger a, BigInteger b, BigInteger n) {
        BigInteger d = ONE;
        a = a.mod(n);
        for (int i = b.bitLength() - 1; i >= 0; i--) {
            d = d.multiply(d).mod(n);
            if (b.testBit(i)) d = d.multiply(a).mod(n);
        }
        return d.mod(n);
    }

    /** CLRS WITNESS(a, n) for odd n > 2. */
    public static boolean witness(BigInteger a, BigInteger n) {
        BigInteger nm1 = n.subtract(ONE), u = nm1;
        int t = 0;
        while (!u.testBit(0)) { u = u.shiftRight(1); t++; }
        BigInteger x = modExp(a, u, n);
        for (int i = 0; i < t; i++) {
            BigInteger xn = x.multiply(x).mod(n);
            if (xn.equals(ONE) && !x.equals(ONE) && !x.equals(nm1)) return true;
            x = xn;
        }
        return !x.equals(ONE);
    }

    /** MILLER-RABIN(n, s) for odd n > 2: returns the witness found, or 0 if n is probably prime. */
    public static long millerRabin(long n, int s, SplitMix64 rng) {
        BigInteger N = BigInteger.valueOf(n);
        for (int j = 0; j < s; j++) {
            long a = rng.randint(1, n - 1);
            if (witness(BigInteger.valueOf(a), N)) return a;
        }
        return 0;
    }

    static long randomPrime(long lo, long hi, SplitMix64 rng, int rounds, String which, List<Candidate> tried) {
        while (true) {
            long c = (lo + rng.below(hi - lo)) | 1;
            if (c >= hi) c -= 2;
            long w = millerRabin(c, rounds, rng);
            tried.add(new Candidate(which, c, w == 0, w));
            if (w == 0) return c;
        }
    }

    public static Key generateKeys(long seed, long lo, long hi, long e, int rounds) {
        SplitMix64 rng = new SplitMix64(seed);
        List<Candidate> tried = new ArrayList<>();
        BigInteger E = BigInteger.valueOf(e);
        BigInteger p = BigInteger.valueOf(randomPrime(lo, hi, rng, rounds, "p", tried)), q, phi;
        while (true) {
            q = BigInteger.valueOf(randomPrime(lo, hi, rng, rounds, "q", tried));
            phi = p.subtract(ONE).multiply(q.subtract(ONE));
            if (!q.equals(p) && extendedEuclid(E, phi)[0].equals(ONE) && E.compareTo(phi) < 0) break;
        }
        BigInteger d = extendedEuclid(E, phi)[1].mod(phi);
        return new Key(p, q, p.multiply(q), phi, E, d, tried);
    }

    public static BigInteger encrypt(BigInteger m, Key k) {
        if (m.signum() < 0 || m.compareTo(k.n()) >= 0) throw new IllegalArgumentException("message block must be in [0, n)");
        return modExp(m, k.e(), k.n());
    }

    public static BigInteger decrypt(BigInteger c, Key k) { return modExp(c, k.d(), k.n()); }

    public static BigInteger sign(BigInteger h, Key k) { return modExp(h, k.d(), k.n()); }

    public static boolean verify(BigInteger h, BigInteger sigma, Key k) { return modExp(sigma, k.e(), k.n()).equals(h.mod(k.n())); }

    /** Two ASCII bytes per block, big-endian; odd length padded with a space. */
    public static List<BigInteger> textToBlocks(String text) {
        byte[] b = (text.length() % 2 == 1 ? text + " " : text).getBytes(StandardCharsets.US_ASCII);
        List<BigInteger> out = new ArrayList<>();
        for (int i = 0; i < b.length; i += 2) out.add(BigInteger.valueOf((b[i] & 0xff) * 256L + (b[i + 1] & 0xff)));
        return out;
    }

    public static String blocksToText(List<BigInteger> blocks) {
        StringBuilder sb = new StringBuilder();
        for (BigInteger m : blocks) { int v = m.intValueExact(); sb.append((char) (v / 256)).append((char) (v % 256)); }
        return sb.toString();
    }

    /** SHA-256 as a big-endian integer, mod n. */
    public static BigInteger digest(byte[] data, BigInteger n) {
        try {
            return new BigInteger(1, MessageDigest.getInstance("SHA-256").digest(data)).mod(n);
        } catch (NoSuchAlgorithmException ex) {
            throw new IllegalStateException(ex);
        }
    }

    static String str(String json, String name) {
        Matcher m = Pattern.compile("\"" + name + "\"\\s*:\\s*\"([^\"]*)\"").matcher(json);
        if (!m.find()) throw new IllegalArgumentException("missing " + name);
        return m.group(1);
    }

    static long num(String json, String name) {
        Matcher m = Pattern.compile("\"" + name + "\"\\s*:\\s*(-?\\d+)").matcher(json);
        if (!m.find()) throw new IllegalArgumentException("missing " + name);
        return Long.parseLong(m.group(1));
    }

    static Key keyFrom(String json) {
        return generateKeys(num(json, "seed"), num(json, "prime_min"), num(json, "prime_max"), num(json, "e"), (int) num(json, "miller_rabin_rounds"));
    }

    static String join(List<BigInteger> xs) { return xs.stream().map(String::valueOf).collect(Collectors.joining(" ")); }

    public static void main(String[] args) throws IOException {
        Path cfgPath = Path.of(args.length > 0 ? args[0] : "../data/rsa_setup.json");
        String json = Files.readString(cfgPath);
        Key k = keyFrom(json);
        System.out.println("Candidates tried: " + k.tried().size() + "  p = " + k.p() + "  q = " + k.q());
        System.out.println("n = " + k.n() + "  phi = " + k.phi() + "  e = " + k.e() + "  d = " + k.d());
        List<BigInteger> blocks = textToBlocks(str(json, "message"));
        List<BigInteger> cipher = new ArrayList<>(), plain = new ArrayList<>();
        for (BigInteger m : blocks) cipher.add(encrypt(m, k));
        for (BigInteger c : cipher) plain.add(decrypt(c, k));
        System.out.println("Message blocks: " + join(blocks));
        System.out.println("Ciphertext:     " + join(cipher));
        System.out.println("Decrypted: " + blocksToText(plain));
        byte[] doc = Files.readAllBytes(cfgPath.resolveSibling(str(json, "update_file")));
        BigInteger h = digest(doc, k.n()), sigma = sign(h, k);
        byte[] tampered = new String(doc, StandardCharsets.US_ASCII).replace("2.4.1", "2.4.2").getBytes(StandardCharsets.US_ASCII);
        BigInteger h2 = digest(tampered, k.n());
        System.out.println("Update digest h = " + h + "  signature = " + sigma + "  valid: " + (verify(h, sigma, k) ? "True" : "False"));
        System.out.println("Tampered digest h' = " + h2 + "  signature valid: " + (verify(h2, sigma, k) ? "True" : "False"));
    }
}
