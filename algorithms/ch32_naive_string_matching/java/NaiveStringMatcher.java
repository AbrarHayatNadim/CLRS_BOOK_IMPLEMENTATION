import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

/**
 * Naive string matching (CLRS 4th ed., Section 32.1): screen card-transaction
 * descriptions for a scam keyword such as "GIFT". Counts character comparisons.
 *
 * Run: javac NaiveStringMatcher.java && java NaiveStringMatcher ../data
 */
public final class NaiveStringMatcher {
    public static final class Stats { public long comparisons; }

    private NaiveStringMatcher() { }

    /** CLRS NAIVE-STRING-MATCHER: every valid shift (0-based), overlaps included. */
    public static List<Integer> match(String t, String p, Stats st) {
        int n = t.length(), m = p.length();
        List<Integer> shifts = new ArrayList<>();
        if (m == 0) { for (int s = 0; s <= n; s++) shifts.add(s); return shifts; }
        for (int s = 0; s <= n - m; s++) {          // CLRS: for s = 0 to n - m
            int k = 0;                               // compare P[k] with T[s+k], left to right
            while (k < m) {
                st.comparisons++;
                if (t.charAt(s + k) != p.charAt(k)) break;
                k++;
            }
            if (k == m) shifts.add(s);               // pattern occurs with shift s
        }
        return shifts;
    }

    public static void main(String[] args) throws IOException {
        Path dir = Path.of(args.length > 0 ? args[0] : "../data");
        String keyword = Files.readString(dir.resolve("keyword.txt")).strip();
        List<String> lines = Files.readAllLines(dir.resolve("transactions.csv"));
        Stats st = new Stats();
        int flagged = 0, total = 0, rows = 0;
        System.out.println("Keyword: " + keyword);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",", 2);
            List<Integer> s = match(f[1], keyword, st);
            rows++;
            total += s.size();
            if (!s.isEmpty()) flagged++;
            System.out.println(f[0] + " " + f[1] + " -> " + (s.isEmpty() ? "clear" : "FLAG at shifts " + s));
        }
        System.out.println("Flagged: " + flagged + " of " + rows + "  Matches: " + total + "  Comparisons: " + st.comparisons);
    }
}
