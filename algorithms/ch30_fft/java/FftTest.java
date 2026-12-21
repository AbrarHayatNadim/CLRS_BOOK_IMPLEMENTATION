import java.math.BigInteger;
import java.nio.file.Path;
import java.util.Arrays;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java FftTest */
public final class FftTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    static long[] naive(long[] a, long[] b) {
        if (a.length == 0 || b.length == 0) return new long[0];
        long[] c = new long[a.length + b.length - 1];
        for (int i = 0; i < a.length; i++) for (int j = 0; j < b.length; j++) c[i + j] += a[i] * b[j];
        return c;
    }

    public static void main(String[] args) throws Exception {
        Random rng = new Random(4);
        for (int n = 1; n <= 32; n *= 2) {
            Fft.Complex[] a = new Fft.Complex[n];
            for (int i = 0; i < n; i++) a[i] = new Fft.Complex(rng.nextDouble() * 6 - 3, rng.nextDouble() * 6 - 3);
            Fft.Complex[] y = Fft.recursiveFft(a, false);
            boolean ok = true;
            for (int k = 0; k < n; k++) {
                double re = 0, im = 0;
                for (int j = 0; j < n; j++) {
                    double t = 2 * Math.PI * k * j / n, c = Math.cos(t), s = Math.sin(t);
                    re += a[j].re() * c - a[j].im() * s;
                    im += a[j].re() * s + a[j].im() * c;
                }
                ok &= Math.abs(y[k].re() - re) < 1e-9 && Math.abs(y[k].im() - im) < 1e-9;
            }
            check(ok, "FFT = DFT definition, n=" + n);
        }
        check(Fft.multiplyPolynomials(new long[0], new long[] { 1, 2 }).length == 0, "empty");
        check(Arrays.equals(Fft.multiplyPolynomials(new long[] { 3 }, new long[] { 4 }), new long[] { 12 }), "constants");
        check(Fft.multiply("0", "987").equals("0") && Fft.multiply("1", "987").equals("987"), "0 and 1");

        Random r1 = new Random(1);
        for (int rep = 0; rep < 200; rep++) {
            long[] a = new long[1 + r1.nextInt(20)], b = new long[1 + r1.nextInt(20)];
            for (int i = 0; i < a.length; i++) a[i] = r1.nextInt(101) - 50;
            for (int i = 0; i < b.length; i++) b[i] = r1.nextInt(101) - 50;
            check(Arrays.equals(Fft.multiplyPolynomials(a, b), naive(a, b)), "random polynomial " + rep);
        }
        Random r2 = new Random(2);
        for (int rep = 0; rep < 200; rep++) {
            BigInteger x = new BigInteger(1 + r2.nextInt(200), r2), y = new BigInteger(1 + r2.nextInt(200), r2);
            check(Fft.multiply(x.toString(), y.toString()).equals(x.multiply(y).toString()), "random integer " + rep);
        }
        List<String[]> pairs = Fft.load(Path.of("../data/numbers.csv"));
        check(Arrays.equals(Fft.multiplyPolynomials(Fft.digits("1234"), Fft.digits("5678")), new long[] { 32, 52, 61, 60, 34, 16, 5 }), "coefficients");
        for (String[] p : pairs)
            check(Fft.multiply(p[0], p[1]).equals(new BigInteger(p[0]).multiply(new BigInteger(p[1])).toString()), "data " + p[0]);
        check(Fft.multiply("1234", "5678").equals("7006652"), "1234 x 5678");
        System.out.println("All " + passed + " checks passed.");
    }
}
