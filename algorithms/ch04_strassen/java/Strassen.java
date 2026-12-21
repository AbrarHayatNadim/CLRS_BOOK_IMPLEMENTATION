import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

/**
 * Strassen's algorithm (CLRS 4th ed., Section 4.2): count two-leg flight itineraries
 * (origin -> hub -> destination) with 7 recursive half-size products instead of 8.
 *
 * Run: javac Strassen.java && java Strassen ../data/origin_to_hub.csv ../data/hub_to_dest.csv
 */
public final class Strassen {
    public static final class Stats { public long multiplications, additions, calls; }

    public record Table(List<String> rows, List<String> cols, long[][] m) { }

    private Strassen() { }

    static long[][] add(long[][] x, long[][] y, Stats s, int sign) {
        int n = x.length;
        long[][] r = new long[n][n];
        for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) r[i][j] = x[i][j] + sign * y[i][j];
        s.additions += (long) n * n;
        return r;
    }

    static long[][] quad(long[][] m, int qi, int qj) {
        int h = m.length / 2;
        long[][] r = new long[h][h];
        for (int i = 0; i < h; i++) System.arraycopy(m[qi * h + i], qj * h, r[i], 0, h);
        return r;
    }

    /** CLRS STRASSEN for n x n matrices, n a power of 2. */
    public static long[][] square(long[][] a, long[][] b, Stats s) {
        s.calls++;
        int n = a.length;
        if (n == 1) { s.multiplications++; return new long[][] { { a[0][0] * b[0][0] } }; }
        long[][] a11 = quad(a, 0, 0), a12 = quad(a, 0, 1), a21 = quad(a, 1, 0), a22 = quad(a, 1, 1);   // step 1
        long[][] b11 = quad(b, 0, 0), b12 = quad(b, 0, 1), b21 = quad(b, 1, 0), b22 = quad(b, 1, 1);
        long[][] s1 = add(b12, b22, s, -1), s2 = add(a11, a12, s, 1), s3 = add(a21, a22, s, 1),          // step 2
                 s4 = add(b21, b11, s, -1), s5 = add(a11, a22, s, 1), s6 = add(b11, b22, s, 1),
                 s7 = add(a12, a22, s, -1), s8 = add(b21, b22, s, 1), s9 = add(a11, a21, s, -1),
                 s10 = add(b11, b12, s, 1);
        long[][] p1 = square(a11, s1, s), p2 = square(s2, b22, s), p3 = square(s3, b11, s),             // step 3
                 p4 = square(a22, s4, s), p5 = square(s5, s6, s), p6 = square(s7, s8, s), p7 = square(s9, s10, s);
        long[][] c11 = add(add(add(p5, p4, s, 1), p2, s, -1), p6, s, 1);                                 // step 4
        long[][] c12 = add(p1, p2, s, 1);
        long[][] c21 = add(p3, p4, s, 1);
        long[][] c22 = add(add(add(p5, p1, s, 1), p3, s, -1), p7, s, -1);
        int h = n / 2;
        long[][] c = new long[n][n];
        for (int i = 0; i < h; i++) {
            System.arraycopy(c11[i], 0, c[i], 0, h);
            System.arraycopy(c12[i], 0, c[i], h, h);
            System.arraycopy(c21[i], 0, c[h + i], 0, h);
            System.arraycopy(c22[i], 0, c[h + i], h, h);
        }
        return c;
    }

    /** A x B for square matrices of any size (zero-padded to a power of 2). */
    public static long[][] multiply(long[][] a, long[][] b, Stats s) {
        int n = a.length;
        if (n == 0) return new long[0][0];
        if (b.length != n) throw new IllegalArgumentException("A and B must be square matrices of the same size");
        for (int i = 0; i < n; i++)
            if (a[i].length != n || b[i].length != n) throw new IllegalArgumentException("A and B must be square matrices of the same size");
        int m = 1;
        while (m < n) m *= 2;
        long[][] p = new long[m][m], q = new long[m][m];
        for (int i = 0; i < n; i++) { System.arraycopy(a[i], 0, p[i], 0, n); System.arraycopy(b[i], 0, q[i], 0, n); }
        long[][] c = square(p, q, s), out = new long[n][n];
        for (int i = 0; i < n; i++) System.arraycopy(c[i], 0, out[i], 0, n);
        return out;
    }

    static Table load(Path csv) throws IOException {
        List<String> lines = Files.readAllLines(csv);
        String[] head = lines.get(0).split(",");
        List<String> rows = new ArrayList<>();
        List<long[]> vals = new ArrayList<>();
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",");
            rows.add(f[0]);
            long[] v = new long[f.length - 1];
            for (int i = 1; i < f.length; i++) v[i - 1] = Long.parseLong(f[i].trim());
            vals.add(v);
        }
        return new Table(rows, List.of(head).subList(1, head.length), vals.toArray(new long[0][]));
    }

    public static void main(String[] args) throws IOException {
        Table a = load(Path.of(args.length > 0 ? args[0] : "../data/origin_to_hub.csv"));
        Table b = load(Path.of(args.length > 1 ? args[1] : "../data/hub_to_dest.csv"));
        Stats s = new Stats();
        long[][] c = multiply(a.m(), b.m(), s);
        System.out.println("Two-leg itineraries per day: " + String.join(", ", b.cols()));
        long best = -1; String bo = "", bd = "";
        for (int i = 0; i < c.length; i++) {
            StringBuilder sb = new StringBuilder("  " + a.rows().get(i) + ":");
            for (int j = 0; j < c[i].length; j++) {
                sb.append(String.format(" %3d", c[i][j]));
                // same tie rule as Python's max over (value, origin, dest) tuples
                String o = a.rows().get(i), d = b.cols().get(j);
                if (c[i][j] > best || (c[i][j] == best && (o.compareTo(bo) > 0 || (o.equals(bo) && d.compareTo(bd) > 0)))) {
                    best = c[i][j]; bo = o; bd = d;
                }
            }
            System.out.println(sb);
        }
        System.out.println("Best connected: " + bo + " -> " + bd + " with " + best + " itineraries");
        int n = c.length;
        System.out.println("Strassen: " + s.multiplications + " multiplications, " + s.additions + " additions, " + s.calls + " calls");
        System.out.println("Standard: " + (n * n * n) + " multiplications, " + (n * n * (n - 1)) + " additions");
    }
}
