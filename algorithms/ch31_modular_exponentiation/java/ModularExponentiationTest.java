import java.math.BigInteger;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java ModularExponentiationTest */
public final class ModularExponentiationTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    public static void main(String[] args) throws Exception {
        check(ModularExponentiation.modExp(5, 0, 7, null) == 1, "b = 0");
        check(ModularExponentiation.modExp(5, 0, 1, null) == 0, "mod 1");
        check(ModularExponentiation.modExp(7, 560, 561, null) == 1, "CLRS example");
        check(ModularExponentiation.modExp(-2, 3, 7, null) == 6, "negative base");   // (-2)^3 = -8 = 6 (mod 7)
        Random rng = new Random(31);
        for (int k = 0; k < 2000; k++) {
            long n = 1 + Math.floorMod(rng.nextLong(), ModularExponentiation.LONG_SAFE_MODULUS);
            long a = rng.nextLong(), b = Math.floorMod(rng.nextLong(), Long.MAX_VALUE);
            long want = BigInteger.valueOf(a).mod(BigInteger.valueOf(n)).modPow(BigInteger.valueOf(b), BigInteger.valueOf(n)).longValue();
            check(ModularExponentiation.modExp(a, b, n, null) == want, "long " + k);
            BigInteger A = new BigInteger(300, rng), B = new BigInteger(1 + rng.nextInt(300), rng), N = new BigInteger(1 + rng.nextInt(300), rng).add(BigInteger.ONE);
            check(ModularExponentiation.modExp(A, B, N, null).equals(A.modPow(B, N)), "big " + k);
        }
        for (long n = 1; n < 20; n++)
            for (long a = 0; a < n; a++) {
                long acc = 1 % n;
                for (long b = 0; b < 40; b++) {
                    check(ModularExponentiation.modExp(a, b, n, null) == acc, "small " + a + "^" + b + " mod " + n);
                    acc = acc * a % n;
                }
            }
        for (int k = 0; k < 100; k++) {
            BigInteger b = new BigInteger(200, rng).add(BigInteger.ONE);
            ModularExponentiation.Stats s = new ModularExponentiation.Stats();
            ModularExponentiation.modExp(BigInteger.valueOf(3), b, BigInteger.valueOf(1000003), s);
            check(s.squarings == b.bitLength() && s.multiplications == b.bitCount(), "counts " + k);
        }
        String json = Files.readString(Path.of("../data/decrypt_job.json"));
        long n = ModularExponentiation.field(json, "n"), e = ModularExponentiation.field(json, "e");
        long d = ModularExponentiation.field(json, "d"), c = ModularExponentiation.field(json, "ciphertext");
        ModularExponentiation.Stats s = new ModularExponentiation.Stats();
        long m = ModularExponentiation.modExp(c, d, n, s);
        check(m == 65 && s.squarings == 12 && s.multiplications == 5, "decrypt job");
        check(ModularExponentiation.modExp(m, e, n, null) == c, "re-encrypt");
        System.out.println("All " + passed + " checks passed.");
    }
}
