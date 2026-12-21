import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * Extended Euclid (CLRS 4th ed., Section 31.2): compute the private exponent of a toy RSA key,
 * d = e^-1 mod phi(n), from EXTENDED-EUCLID(e, phi) = (1, x, y) with e*x + phi*y = 1.
 * Textbook-sized key: insecure, for illustration only. Values stay below max(a, b), so long is safe.
 *
 * Run: javac ExtendedEuclid.java && java ExtendedEuclid ../data/toy_rsa_key.json
 */
public final class ExtendedEuclid {
    /** (d, x, y) with d = gcd(a, b) = a*x + b*y. */
    public record Result(long d, long x, long y) { }

    private ExtendedEuclid() { }

    /** CLRS EXTENDED-EUCLID(a, b) for a, b >= 0. */
    public static Result extendedEuclid(long a, long b) {
        if (b == 0) return new Result(a, 1, 0);           // CLRS: if b == 0 return (a, 1, 0)
        Result r = extendedEuclid(b, a % b);
        return new Result(r.d(), r.y(), r.x() - (a / b) * r.y()); // (d', y', x' - floor(a/b) y')
    }

    /** x in [0, n) with a*x = 1 (mod n); throws if gcd(a, n) != 1. */
    public static long modInverse(long a, long n) {
        if (n <= 0) throw new IllegalArgumentException("modulus must be positive");
        Result r = extendedEuclid(Math.floorMod(a, n), n);
        if (r.d() != 1) throw new ArithmeticException(a + " has no inverse modulo " + n + " (gcd = " + r.d() + ")");
        return Math.floorMod(r.x(), n);
    }

    static long field(String json, String name) {
        Matcher m = Pattern.compile("\"" + name + "\"\\s*:\\s*(-?\\d+)").matcher(json);
        if (!m.find()) throw new IllegalArgumentException("missing " + name);
        return Long.parseLong(m.group(1));
    }

    public static void main(String[] args) throws IOException {
        String json = Files.readString(Path.of(args.length > 0 ? args[0] : "../data/toy_rsa_key.json"));
        long p = field(json, "p"), q = field(json, "q"), e = field(json, "e");
        long n = p * q, phi = (p - 1) * (q - 1);
        Result r = extendedEuclid(e, phi);
        long d = modInverse(e, phi);
        System.out.println("n = " + n + "  phi(n) = " + phi + "  e = " + e);
        System.out.println("EXTENDED-EUCLID(" + e + ", " + phi + ") = (d=" + r.d() + ", x=" + r.x() + ", y=" + r.y() + "):  "
                + e + "*(" + r.x() + ") + " + phi + "*(" + r.y() + ") = " + (e * r.x() + phi * r.y()));
        System.out.println("Private exponent d = " + r.x() + " mod " + phi + " = " + d
                + "  (check: " + e + "*" + d + " mod " + phi + " = " + (e * d % phi) + ")");
    }
}
