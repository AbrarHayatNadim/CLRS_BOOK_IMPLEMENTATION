import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

/**
 * Standard matrix multiplication (CLRS 4th ed., Section 4.1): stress-test 4 funds
 * under 4 market scenarios. Holdings (RM million) x shocks (RM thousand per RM million)
 * = profit or loss per fund and scenario (RM thousand). Counts scalar multiplications.
 *
 * Run: javac MatrixMultiply.java && java MatrixMultiply ../data/holdings.csv ../data/shocks.csv
 */
public final class MatrixMultiply {
    public static final class Stats { public long multiplications, additions; }

    /** A labelled matrix read from CSV: header = column names, first column = row names. */
    public record Table(List<String> rows, List<String> cols, long[][] m) { }

    private MatrixMultiply() { }

    /** CLRS MATRIX-MULTIPLY: C = A * B with three nested loops (C starts at zero). */
    public static long[][] multiply(long[][] a, long[][] b, Stats s) {
        int p = a.length, q = b.length, r = q == 0 ? 0 : b[0].length;
        for (long[] row : a) if (row.length != q) throw new IllegalArgumentException("columns of A must equal rows of B");
        long[][] c = new long[p][r];
        for (int i = 0; i < p; i++)                  // CLRS: for i = 1 to n
            for (int j = 0; j < r; j++)              // CLRS: for j = 1 to n
                for (int k = 0; k < q; k++) {        // CLRS: for k = 1 to n
                    c[i][j] += a[i][k] * b[k][j];    // c_ij = c_ij + a_ik * b_kj
                    s.multiplications++;
                    s.additions++;
                }
        return c;
    }

    static Table load(Path csv) throws IOException {
        List<String> lines = Files.readAllLines(csv);
        String[] head = lines.get(0).split(",");
        List<String> cols = List.of(head).subList(1, head.length);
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
        return new Table(rows, cols, vals.toArray(new long[0][]));
    }

    public static void main(String[] args) throws IOException {
        Table h = load(Path.of(args.length > 0 ? args[0] : "../data/holdings.csv"));
        Table sh = load(Path.of(args.length > 1 ? args[1] : "../data/shocks.csv"));
        Stats s = new Stats();
        long[][] e = multiply(h.m(), sh.m(), s);
        System.out.println("Fund P&L by scenario (RM thousand): " + String.join(", ", sh.cols()));
        long worst = Long.MAX_VALUE; String wf = "", ws = "";
        for (int i = 0; i < e.length; i++) {
            StringBuilder sb = new StringBuilder("  " + h.rows().get(i) + ":");
            for (int j = 0; j < e[i].length; j++) {
                sb.append(String.format(" %6d", e[i][j]));
                if (e[i][j] < worst) { worst = e[i][j]; wf = h.rows().get(i); ws = sh.cols().get(j); }
            }
            System.out.println(sb);
        }
        System.out.println("Worst case: " + wf + " under " + ws + " = " + worst + " thousand");
        System.out.println("Scalar multiplications: " + s.multiplications + "  Additions: " + s.additions);
    }
}
