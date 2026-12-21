import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.StringJoiner;

/**
 * Matrix-chain multiplication (CLRS 4th ed., Section 14.2): choose the cheapest order
 * for a chain of matrix products in a scoring pipeline.
 * MATRIX-CHAIN-ORDER fills m[i][j] (fewest scalar multiplications for matrices i..j)
 * and s[i][j] (best split k: (i..k)(k+1..j)); PRINT-OPTIMAL-PARENS reads the order back.
 * Indices are 0-based: matrix t is p[t] x p[t+1] (CLRS A_{t+1}).
 *
 * Run: javac MatrixChain.java && java MatrixChain ../data/scoring_pipeline.csv
 */
public final class MatrixChain {
    public static final class Counter { public long checks; }

    public record Result(long[][] m, int[][] s) { }

    private MatrixChain() { }

    /** CLRS MATRIX-CHAIN-ORDER(p, n). */
    public static Result order(int[] p, Counter c) {
        int n = p.length - 1;
        long[][] m = new long[n][n];                 // m[i][i] = 0
        int[][] s = new int[n][n];
        for (int l = 2; l <= n; l++) {               // CLRS: for l = 2 to n (chain length)
            for (int i = 0; i <= n - l; i++) {
                int j = i + l - 1;
                m[i][j] = Long.MAX_VALUE;            // CLRS: m[i, j] = infinity
                for (int k = i; k < j; k++) {        // CLRS: for k = i to j - 1
                    long q = m[i][k] + m[k + 1][j] + (long) p[i] * p[k + 1] * p[j + 1];
                    if (c != null) c.checks++;
                    if (q < m[i][j]) { m[i][j] = q; s[i][j] = k; }
                }
            }
        }
        return new Result(m, s);
    }

    /** CLRS PRINT-OPTIMAL-PARENS(s, i, j), returned as a string. */
    public static String parens(int[][] s, int i, int j) {
        if (i == j) return "A" + (i + 1);
        int k = s[i][j];
        return "(" + parens(s, i, k) + parens(s, k + 1, j) + ")";
    }

    public static long leftToRightCost(int[] p) {
        long total = 0;
        for (int k = 1; k < p.length - 1; k++) total += (long) p[0] * p[k] * p[k + 1];
        return total;
    }

    /** Plain triple-loop product; cnt[0] counts scalar multiplications. */
    public static long[][] multiply(long[][] a, long[][] b, long[] cnt) {
        int rows = a.length, inner = b.length, cols = b[0].length;
        if (cnt != null) cnt[0] += (long) rows * inner * cols;
        long[][] out = new long[rows][cols];
        for (int r = 0; r < rows; r++)
            for (int t = 0; t < inner; t++)
                for (int col = 0; col < cols; col++) out[r][col] += a[r][t] * b[t][col];
        return out;
    }

    /** Multiply mats[i..j] in the order recorded in s. */
    public static long[][] chainMultiply(long[][][] mats, int[][] s, int i, int j, long[] cnt) {
        if (i == j) return mats[i];
        int k = s[i][j];
        return multiply(chainMultiply(mats, s, i, k, cnt), chainMultiply(mats, s, k + 1, j, cnt), cnt);
    }

    /** Reads name,role,rows,cols and returns p = [rows of first, cols of each]. */
    static int[] load(Path csv) throws IOException {
        List<int[]> dims = new ArrayList<>();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",");
            dims.add(new int[] { Integer.parseInt(f[2].trim()), Integer.parseInt(f[3].trim()) });
        }
        int[] p = new int[dims.size() + 1];
        p[0] = dims.get(0)[0];
        for (int t = 0; t < dims.size(); t++) {
            if (t > 0 && dims.get(t - 1)[1] != dims.get(t)[0]) throw new IllegalArgumentException("incompatible sizes");
            p[t + 1] = dims.get(t)[1];
        }
        return p;
    }

    public static void main(String[] args) throws IOException {
        int[] p = load(Path.of(args.length > 0 ? args[0] : "../data/scoring_pipeline.csv"));
        int n = p.length - 1;
        Counter c = new Counter();
        Result r = order(p, c);
        StringJoiner pj = new StringJoiner(" ");
        for (int x : p) pj.add(String.valueOf(x));
        System.out.println("Matrices: " + n + "  p = " + pj);
        System.out.println("Optimal order: " + parens(r.s(), 0, n - 1));
        System.out.println("Scalar multiplications: " + r.m()[0][n - 1] + " (left to right: " + leftToRightCost(p) + ")");
        System.out.println("First split: after A" + (r.s()[0][n - 1] + 1));
        System.out.println("Subproblems: " + n * (n - 1) / 2 + "  Split checks: " + c.checks);
    }
}
