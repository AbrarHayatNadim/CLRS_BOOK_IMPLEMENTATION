import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.StringJoiner;

/**
 * Longest common subsequence (CLRS 4th ed., Section 14.4): diff two versions of a loan
 * agreement clause by clause. LCS-LENGTH fills c[i][j] (LCS length of the prefixes) and
 * b[i][j] (direction); PRINT-LCS follows b back from c[m][n].
 * Row 0 and column 0 are the empty prefixes; X.get(i - 1) is CLRS x_i.
 *
 * Run: javac LCS.java && java LCS ../data/contract_v1.txt ../data/contract_v2.txt
 */
public final class LCS {
    public static final char DIAG = '\u2196', UP = '\u2191', LEFT = '\u2190';

    public record Tables(int[][] c, char[][] b) { }

    private LCS() { }

    /** CLRS LCS-LENGTH(X, Y, m, n). */
    public static <T> Tables lcsLength(List<T> x, List<T> y) {
        int m = x.size(), n = y.size();
        int[][] c = new int[m + 1][n + 1];
        char[][] b = new char[m + 1][n + 1];
        for (int i = 1; i <= m; i++) {
            for (int j = 1; j <= n; j++) {
                if (x.get(i - 1).equals(y.get(j - 1))) { c[i][j] = c[i - 1][j - 1] + 1; b[i][j] = DIAG; }
                else if (c[i - 1][j] >= c[i][j - 1]) { c[i][j] = c[i - 1][j]; b[i][j] = UP; }   // ties go up
                else { c[i][j] = c[i][j - 1]; b[i][j] = LEFT; }
            }
        }
        return new Tables(c, b);
    }

    /** CLRS PRINT-LCS(b, X, i, j), returned as a list. */
    public static <T> List<T> printLcs(char[][] b, List<T> x, int i, int j) {
        List<T> out = new ArrayList<>();
        while (i > 0 && j > 0) {
            if (b[i][j] == DIAG) { out.add(x.get(i - 1)); i--; j--; }
            else if (b[i][j] == UP) i--;
            else j--;
        }
        Collections.reverse(out);
        return out;
    }

    public static <T> List<T> lcs(List<T> x, List<T> y) {
        return printLcs(lcsLength(x, y).b(), x, x.size(), y.size());
    }

    /** Edit script X -> Y: "=t" kept, "-t" removed, "+t" added, in document order. */
    public static List<String> diff(List<String> x, List<String> y) {
        char[][] b = lcsLength(x, y).b();
        List<String> ops = new ArrayList<>();
        int i = x.size(), j = y.size();
        while (i > 0 || j > 0) {
            if (i > 0 && j > 0 && b[i][j] == DIAG) { ops.add("=" + x.get(i - 1)); i--; j--; }
            else if (i > 0 && (j == 0 || b[i][j] == UP)) { ops.add("-" + x.get(i - 1)); i--; }
            else { ops.add("+" + y.get(j - 1)); j--; }
        }
        Collections.reverse(ops);
        return ops;
    }

    static List<String> load(Path p) throws IOException {
        List<String> out = new ArrayList<>();
        for (String line : Files.readAllLines(p)) if (!line.isBlank()) out.add(line.strip());
        return out;
    }

    private static String pick(List<String> ops, char op) {
        StringJoiner j = new StringJoiner(", ");
        for (String o : ops) if (o.charAt(0) == op) j.add(o.substring(1));
        return j.toString();
    }

    public static void main(String[] args) throws IOException {
        List<String> x = load(Path.of(args.length > 0 ? args[0] : "../data/contract_v1.txt"));
        List<String> y = load(Path.of(args.length > 1 ? args[1] : "../data/contract_v2.txt"));
        Tables t = lcsLength(x, y);
        List<String> common = printLcs(t.b(), x, x.size(), y.size());
        List<String> ops = diff(x, y);
        System.out.println("Version 1 clauses: " + x.size() + "  Version 2 clauses: " + y.size());
        System.out.println("LCS length: " + t.c()[x.size()][y.size()]);
        System.out.println("Unchanged, in order: " + String.join(", ", common));
        System.out.println("Removed: " + pick(ops, '-'));
        System.out.println("Added: " + pick(ops, '+'));
        System.out.println("Diff: " + String.join(" ", ops));
        System.out.println("Table cells filled: " + x.size() * y.size());
    }
}
