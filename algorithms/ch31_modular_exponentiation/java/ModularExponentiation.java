import java.io.IOException;
import java.math.BigInteger;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * Modular exponentiation by repeated squaring (CLRS 4th ed., Section 31.6): decrypt a toy RSA
 * ciphertext, m = c^d mod n. Left-to-right over the bits of the exponent: square, and multiply
 * by a when the bit is 1. The long version needs n <= 3037000499 so that (n-1)^2 fits in a long;
 * the BigInteger version runs the same loop for any size.
 *
 * Run: javac ModularExponentiation.java && java ModularExponentiation ../data/decrypt_job.json
 */
public final class ModularExponentiation {
    public static final class Stats { public long squarings, multiplications; }

    static final long LONG_SAFE_MODULUS = 3_037_000_499L;   // floor(sqrt(Long.MAX_VALUE))

    private ModularExponentiation() { }

    /** a^b mod n with longs; requires 1 <= n <= 3037000499 and b >= 0. */
    public static long modExp(long a, long b, long n, Stats s) {
        if (n < 1 || n > LONG_SAFE_MODULUS || b < 0) throw new IllegalArgumentException("need 1 <= n <= 3037000499, b >= 0");
        a = Math.floorMod(a, n);
        long c = 0, d = 1;
        for (int i = 63 - Long.numberOfLeadingZeros(b); i >= 0; i--) {   // for i = k downto 0
            c = 2 * c;
            d = d * d % n;                                               // square
            if (s != null) s.squarings++;
            if (((b >>> i) & 1) == 1) {
                c = c + 1;
                d = d * a % n;                                           // multiply
                if (s != null) s.multiplications++;
            }
        }
        return d % n;
    }

    /** The same loop over BigInteger, for moduli of any size. */
    public static BigInteger modExp(BigInteger a, BigInteger b, BigInteger n, Stats s) {
        if (n.signum() <= 0 || b.signum() < 0) throw new IllegalArgumentException("need n >= 1 and b >= 0");
        a = a.mod(n);
        BigInteger d = BigInteger.ONE;
        for (int i = b.bitLength() - 1; i >= 0; i--) {
            d = d.multiply(d).mod(n);
            if (s != null) s.squarings++;
            if (b.testBit(i)) {
                d = d.multiply(a).mod(n);
                if (s != null) s.multiplications++;
            }
        }
        return d.mod(n);
    }

    static long field(String json, String name) {
        Matcher m = Pattern.compile("\"" + name + "\"\\s*:\\s*(-?\\d+)").matcher(json);
        if (!m.find()) throw new IllegalArgumentException("missing " + name);
        return Long.parseLong(m.group(1));
    }

    public static void main(String[] args) throws IOException {
        String json = Files.readString(Path.of(args.length > 0 ? args[0] : "../data/decrypt_job.json"));
        long n = field(json, "n"), e = field(json, "e"), d = field(json, "d"), c = field(json, "ciphertext");
        Stats s = new Stats();
        long m = modExp(c, d, n, s);
        System.out.println("Decrypt: " + c + "^" + d + " mod " + n + " = " + m);
        System.out.println("Exponent bits: " + Long.toBinaryString(d) + " (" + (64 - Long.numberOfLeadingZeros(d)) + " bits)  squarings: "
                + s.squarings + "  multiplications: " + s.multiplications + "  (naive: " + (d - 1) + " multiplications)");
        System.out.println("Re-encrypt check: " + m + "^" + e + " mod " + n + " = " + modExp(m, e, n, null));
    }
}
