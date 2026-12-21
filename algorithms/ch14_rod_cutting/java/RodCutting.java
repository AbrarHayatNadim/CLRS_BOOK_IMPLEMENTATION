import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.StringJoiner;
import java.util.TreeMap;

/**
 * Rod cutting (CLRS 4th ed., Section 14.1): cut an 8-metre steel bar into pieces
 * that sell for the most. CUT-ROD, MEMOIZED-CUT-ROD, BOTTOM-UP-CUT-ROD,
 * EXTENDED-BOTTOM-UP-CUT-ROD and PRINT-CUT-ROD-SOLUTION.
 * p[i - 1] is the price of a piece of length i; r[j], s[j] are indexed by length.
 *
 * Run: javac RodCutting.java && java RodCutting ../data/steel_bar_prices.csv
 */
public final class RodCutting {
    public static final class Counter { public long calls, checks; }

    public record Result(int[] r, int[] s) { }

    private RodCutting() { }

    /** CLRS CUT-ROD(p, n): plain recursion, 2^n calls. */
    public static int cutRod(int[] p, int n, Counter c) {
        if (c != null) c.calls++;
        if (n == 0) return 0;
        int q = Integer.MIN_VALUE;
        for (int i = 1; i <= n; i++) q = Math.max(q, p[i - 1] + cutRod(p, n - i, c));
        return q;
    }

    /** CLRS MEMOIZED-CUT-ROD(p, n). */
    public static int memoizedCutRod(int[] p, int n, Counter c) {
        int[] r = new int[n + 1];
        Arrays.fill(r, Integer.MIN_VALUE);           // "not yet known"
        return memoAux(p, n, r, c);
    }

    private static int memoAux(int[] p, int j, int[] r, Counter c) {   // CLRS MEMOIZED-CUT-ROD-AUX
        if (c != null) c.calls++;
        if (r[j] >= 0) return r[j];
        int q = 0;
        if (j > 0) {
            q = Integer.MIN_VALUE;
            for (int i = 1; i <= j; i++) q = Math.max(q, p[i - 1] + memoAux(p, j - i, r, c));
        }
        r[j] = q;
        return q;
    }

    /** CLRS BOTTOM-UP-CUT-ROD(p, n). */
    public static int bottomUpCutRod(int[] p, int n) {
        int[] r = new int[n + 1];                    // r[0] = 0
        for (int j = 1; j <= n; j++) {
            int q = Integer.MIN_VALUE;
            for (int i = 1; i <= j; i++) q = Math.max(q, p[i - 1] + r[j - i]);
            r[j] = q;
        }
        return r[n];
    }

    /** CLRS EXTENDED-BOTTOM-UP-CUT-ROD(p, n): r[j] best revenue, s[j] best first piece. */
    public static Result extendedBottomUpCutRod(int[] p, int n, Counter c) {
        int[] r = new int[n + 1], s = new int[n + 1];
        for (int j = 1; j <= n; j++) {               // CLRS: for j = 1 to n
            int q = Integer.MIN_VALUE;
            for (int i = 1; i <= j; i++) {           // CLRS: for i = 1 to j
                int v = p[i - 1] + r[j - i];
                if (c != null) c.checks++;
                if (q < v) { q = v; s[j] = i; }      // first best i wins ties
            }
            r[j] = q;
        }
        return new Result(r, s);
    }

    /** CLRS PRINT-CUT-ROD-SOLUTION, returning the piece lengths. */
    public static List<Integer> solution(int[] s, int n) {
        List<Integer> out = new ArrayList<>();
        while (n > 0) { out.add(s[n]); n -= s[n]; }
        return out;
    }

    static int[] load(Path csv) throws IOException {
        TreeMap<Integer, Integer> byLength = new TreeMap<>();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",");
            byLength.put(Integer.parseInt(f[0].trim()), Integer.parseInt(f[1].trim()));
        }
        return byLength.values().stream().mapToInt(Integer::intValue).toArray();
    }

    static String join(int[] a) {
        StringJoiner j = new StringJoiner(" ");
        for (int x : a) j.add(String.valueOf(x));
        return j.toString();
    }

    public static void main(String[] args) throws IOException {
        int[] p = load(Path.of(args.length > 0 ? args[0] : "../data/steel_bar_prices.csv"));
        int n = p.length;
        Counter c = new Counter(), naive = new Counter();
        Result res = extendedBottomUpCutRod(p, n, c);
        int check = cutRod(p, n, naive);
        if (check != res.r()[n] || memoizedCutRod(p, n, null) != check || bottomUpCutRod(p, n) != check)
            throw new IllegalStateException("procedures disagree");
        StringJoiner cuts = new StringJoiner(" + ");
        for (int x : solution(res.s(), n)) cuts.add(x + " m");
        System.out.println("Bar length: " + n + " m");
        System.out.println("Best revenue: RM " + res.r()[n] + " (uncut bar: RM " + p[n - 1] + ")");
        System.out.println("Cuts: " + cuts);
        System.out.println("r: " + join(res.r()));
        System.out.println("s: " + join(res.s()));
        System.out.println("CUT-ROD calls: " + naive.calls + "  Bottom-up candidate checks: " + c.checks);
    }
}
