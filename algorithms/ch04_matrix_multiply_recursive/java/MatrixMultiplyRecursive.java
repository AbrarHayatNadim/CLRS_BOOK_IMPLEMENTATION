import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

/**
 * Divide-and-conquer matrix multiplication with index calculation (CLRS 4th ed., Section 4.1,
 * MATRIX-MULTIPLY-RECURSIVE): a central kitchen computes the ingredients each outlet needs.
 * Quadrants are addressed by row/column offsets (no copying); 8 recursive calls per level.
 *
 * Run: javac MatrixMultiplyRecursive.java && java MatrixMultiplyRecursive ../data/orders.csv ../data/recipes.csv
 */
public final class MatrixMultiplyRecursive {
    public static final class Stats { public long multiplications, calls; public int maxDepth; }

    public record Table(List<String> rows, List<String> cols, long[][] m) { }

    /** The 8 recursive calls: {C quadrant row, col, A quadrant row, col, B quadrant row, col}. */
    static final int[][] CALLS = {
        { 0, 0, 0, 0, 0, 0 }, { 0, 0, 0, 1, 1, 0 }, { 0, 1, 0, 0, 0, 1 }, { 0, 1, 0, 1, 1, 1 },
        { 1, 0, 1, 0, 0, 0 }, { 1, 0, 1, 1, 1, 0 }, { 1, 1, 1, 0, 0, 1 }, { 1, 1, 1, 1, 1, 1 } };

    private MatrixMultiplyRecursive() { }

    /** CLRS MATRIX-MULTIPLY-RECURSIVE: C[cr.., cc..] += A[ar.., ac..] * B[br.., bc..], all n x n. */
    public static void recurse(long[][] a, long[][] b, long[][] c, int n,
                               int ar, int ac, int br, int bc, int cr, int cc, Stats s, int depth) {
        s.calls++;
        s.maxDepth = Math.max(s.maxDepth, depth);
        if (n == 1) {                                     // CLRS: c11 = c11 + a11 * b11
            c[cr][cc] += a[ar][ac] * b[br][bc];
            s.multiplications++;
            return;
        }
        int h = n / 2;                                    // CLRS: partition by index calculation
        for (int[] k : CALLS)
            recurse(a, b, c, h, ar + k[2] * h, ac + k[3] * h, br + k[4] * h, bc + k[5] * h,
                    cr + k[0] * h, cc + k[1] * h, s, depth + 1);
    }

    /** A x B for square matrices of any size: pad to the next power of 2, recurse, trim. */
    public static long[][] multiply(long[][] a, long[][] b, Stats s) {
        int n = a.length;
        if (n == 0) return new long[0][0];
        if (b.length != n) throw new IllegalArgumentException("A and B must be square matrices of the same size");
        for (int i = 0; i < n; i++)
            if (a[i].length != n || b[i].length != n) throw new IllegalArgumentException("A and B must be square matrices of the same size");
        int m = 1;
        while (m < n) m *= 2;
        long[][] p = new long[m][m], q = new long[m][m], c = new long[m][m];
        for (int i = 0; i < n; i++) {
            System.arraycopy(a[i], 0, p[i], 0, n);
            System.arraycopy(b[i], 0, q[i], 0, n);
        }
        recurse(p, q, c, m, 0, 0, 0, 0, 0, 0, s, 0);
        long[][] out = new long[n][n];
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
        Table o = load(Path.of(args.length > 0 ? args[0] : "../data/orders.csv"));
        Table r = load(Path.of(args.length > 1 ? args[1] : "../data/recipes.csv"));
        Stats s = new Stats();
        long[][] need = multiply(o.m(), r.m(), s);
        System.out.println("Ingredients per outlet: " + String.join(", ", r.cols()));
        long[] tot = new long[need[0].length];
        for (int i = 0; i < need.length; i++) {
            StringBuilder sb = new StringBuilder(String.format("  %-6s", o.rows().get(i) + ":"));
            for (int j = 0; j < need[i].length; j++) { sb.append(String.format(" %4d", need[i][j])); tot[j] += need[i][j]; }
            System.out.println(sb);
        }
        StringBuilder t = new StringBuilder("Kitchen total:");
        for (long v : tot) t.append(String.format(" %4d", v));
        System.out.println(t);
        System.out.println("Scalar multiplications: " + s.multiplications + "  Recursive calls: " + s.calls + "  Depth: " + s.maxDepth);
    }
}
