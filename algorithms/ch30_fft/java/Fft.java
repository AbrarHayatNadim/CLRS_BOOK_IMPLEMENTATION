import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

/**
 * RECURSIVE-FFT and polynomial multiplication (CLRS 4th ed., Sections 30.1-30.2): multiply large integers
 * by treating their digits as polynomial coefficients. Evaluate both at the n complex n-th roots of unity
 * (FFT), multiply pointwise, interpolate (inverse FFT), round and carry. Theta(n lg n).
 *
 * Run: javac Fft.java && java Fft ../data/numbers.csv
 */
public final class Fft {
    private Fft() { }

    /** Minimal complex number; multiplication uses (ac - bd) + (ad + bc)i, the same as Python's complex. */
    public record Complex(double re, double im) {
        Complex plus(Complex o) { return new Complex(re + o.re, im + o.im); }
        Complex minus(Complex o) { return new Complex(re - o.re, im - o.im); }
        Complex times(Complex o) { return new Complex(re * o.re - im * o.im, re * o.im + im * o.re); }
    }

    /** CLRS RECURSIVE-FFT; invert = true uses omega_n^-1 (caller divides by n). */
    public static Complex[] recursiveFft(Complex[] a, boolean invert) {
        int n = a.length;
        if (n == 1) return new Complex[] { a[0] };
        double ang = (invert ? -2.0 : 2.0) * Math.PI / n;
        Complex wn = new Complex(Math.cos(ang), Math.sin(ang));   // omega_n = e^{2 pi i / n}
        Complex w = new Complex(1.0, 0.0);
        Complex[] even = new Complex[n / 2], odd = new Complex[n / 2];
        for (int i = 0; i < n / 2; i++) { even[i] = a[2 * i]; odd[i] = a[2 * i + 1]; }
        Complex[] y0 = recursiveFft(even, invert), y1 = recursiveFft(odd, invert);
        Complex[] y = new Complex[n];
        for (int k = 0; k < n / 2; k++) {                          // butterfly
            Complex t = w.times(y1[k]);
            y[k] = y0[k].plus(t);
            y[k + n / 2] = y0[k].minus(t);
            w = w.times(wn);
        }
        return y;
    }

    public static int nextPow2(int m) { int n = 1; while (n < m) n *= 2; return n; }

    /** Coefficients of A(x) B(x), lowest degree first, rounded to integers. */
    public static long[] multiplyPolynomials(long[] a, long[] b) {
        if (a.length == 0 || b.length == 0) return new long[0];
        int m = a.length + b.length - 1, n = nextPow2(m);
        Complex[] pa = new Complex[n], pb = new Complex[n];
        for (int i = 0; i < n; i++) {
            pa[i] = new Complex(i < a.length ? a[i] : 0.0, 0.0);
            pb[i] = new Complex(i < b.length ? b[i] : 0.0, 0.0);
        }
        Complex[] fa = recursiveFft(pa, false), fb = recursiveFft(pb, false), prod = new Complex[n];
        for (int k = 0; k < n; k++) prod[k] = fa[k].times(fb[k]);
        Complex[] c = recursiveFft(prod, true);
        long[] out = new long[m];
        for (int k = 0; k < m; k++) out[k] = Math.round(c[k].re() / n);
        return out;
    }

    public static long[] digits(String s) {
        s = s.strip();
        long[] d = new long[s.length()];
        for (int i = 0; i < s.length(); i++) d[i] = s.charAt(s.length() - 1 - i) - '0';
        return d;
    }

    public static String carry(long[] coeffs) {
        StringBuilder sb = new StringBuilder();
        long c = 0;
        for (long v : coeffs) { c += v; sb.append(c % 10); c /= 10; }
        while (c > 0) { sb.append(c % 10); c /= 10; }
        String s = sb.reverse().toString().replaceFirst("^0+", "");
        return s.isEmpty() ? "0" : s;
    }

    public static String multiply(String x, String y) { return carry(multiplyPolynomials(digits(x), digits(y))); }

    static List<String[]> load(Path csv) throws IOException {
        List<String[]> out = new ArrayList<>();
        List<String> lines = Files.readAllLines(csv);
        for (String l : lines.subList(1, lines.size())) if (!l.isBlank()) out.add(l.split(","));
        return out;
    }

    public static void main(String[] args) throws IOException {
        List<String[]> pairs = load(Path.of(args.length > 0 ? args[0] : "../data/numbers.csv"));
        long[] c = multiplyPolynomials(digits(pairs.get(0)[0]), digits(pairs.get(0)[1]));
        StringBuilder sb = new StringBuilder("convolution coefficients (lowest first):");
        for (long v : c) sb.append(' ').append(v);
        System.out.println(sb);
        for (String[] p : pairs) {
            int n = nextPow2(p[0].length() + p[1].length() - 1);
            System.out.println(p[0] + " x " + p[1] + " = " + multiply(p[0], p[1]) + "  (FFT size " + n + ")");
        }
    }
}
