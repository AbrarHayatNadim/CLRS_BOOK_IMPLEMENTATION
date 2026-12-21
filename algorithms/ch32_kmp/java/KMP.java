import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

/**
 * Knuth-Morris-Pratt matching (CLRS 4th ed., Section 32.4): raise a "flapping link" alert
 * whenever a once-a-minute uplink status log (U = up, D = down) contains UDUDU.
 * pi[q] (q = 1..m) = longest proper prefix of P[0..q) that is also its suffix.
 *
 * Run: javac KMP.java && java KMP ../data
 */
public final class KMP {
    public static final class Stats { public long comparisons, fallbacks; }

    private KMP() { }

    /** CLRS COMPUTE-PREFIX-FUNCTION; pi[0] unused. */
    public static int[] prefixFunction(String p, Stats st) {
        int m = p.length();
        int[] pi = new int[m + 1];
        int k = 0;
        for (int q = 2; q <= m; q++) {                       // for q = 2 to m
            while (k > 0) {                                  // while k > 0 and P[k+1] != P[q]
                st.comparisons++;
                if (p.charAt(k) == p.charAt(q - 1)) break;
                k = pi[k];
            }
            st.comparisons++;
            if (p.charAt(k) == p.charAt(q - 1)) k++;         // if P[k+1] == P[q]
            pi[q] = k;
        }
        return pi;
    }

    /** CLRS KMP-MATCHER: every valid shift (0-based), overlaps included. */
    public static List<Integer> match(String t, String p, int[] pi, Stats st) {
        int n = t.length(), m = p.length();
        List<Integer> shifts = new ArrayList<>();
        if (m == 0) { for (int s = 0; s <= n; s++) shifts.add(s); return shifts; }
        int q = 0;
        for (int i = 0; i < n; i++) {                        // for i = 1 to n
            while (q > 0) {                                  // while q > 0 and P[q+1] != T[i]
                st.comparisons++;
                if (p.charAt(q) == t.charAt(i)) break;
                q = pi[q];
                st.fallbacks++;
            }
            st.comparisons++;
            if (p.charAt(q) == t.charAt(i)) q++;             // next character matches
            if (q == m) {                                    // all of P is matched
                shifts.add(i - m + 1);
                q = pi[q];
                st.fallbacks++;
            }
        }
        return shifts;
    }

    public static List<Integer> match(String t, String p) {
        Stats st = new Stats();
        return match(t, p, prefixFunction(p, st), st);
    }

    public static void main(String[] args) throws IOException {
        Path dir = Path.of(args.length > 0 ? args[0] : "../data");
        String p = Files.readString(dir.resolve("flap_pattern.txt")).strip();
        List<String> times = new ArrayList<>();
        StringBuilder t = new StringBuilder();
        List<String> lines = Files.readAllLines(dir.resolve("link_status.csv"));
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",");
            times.add(f[0]);
            t.append(f[1].strip());
        }
        Stats st = new Stats();
        int[] pi = prefixFunction(p, st);
        System.out.println("Pattern " + p + "  prefix function pi[1.." + p.length() + "] = "
                + Arrays.toString(Arrays.copyOfRange(pi, 1, pi.length)));
        List<Integer> shifts = match(t.toString(), p, pi, st);
        System.out.println("Status log " + t + " (n=" + t.length() + ")");
        List<String> alerts = new ArrayList<>();
        for (int s : shifts) alerts.add(times.get(s + p.length() - 1));
        System.out.println("Flapping at shifts " + shifts + "  Alerts at " + String.join(", ", alerts));
        System.out.println("Comparisons: " + st.comparisons + "  Fallbacks: " + st.fallbacks);
    }
}
