import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

/**
 * String matching with a finite automaton (CLRS 4th ed., Section 32.3): scan one account's
 * login events (F = failed, S = success, L = logout) for the brute-force signature FFFS.
 * COMPUTE-TRANSITION-FUNCTION builds delta; FINITE-AUTOMATON-MATCHER reads each event once.
 *
 * Run: javac FiniteAutomatonMatcher.java && java FiniteAutomatonMatcher ../data
 */
public final class FiniteAutomatonMatcher {
    public static final class Stats { public long suffixChecks, transitions; }

    private FiniteAutomatonMatcher() { }

    /** CLRS COMPUTE-TRANSITION-FUNCTION: delta[q][index of a in sigma], q = 0..m. */
    public static int[][] transitionFunction(String p, String sigma, Stats st) {
        int m = p.length();
        int[][] delta = new int[m + 1][sigma.length()];
        for (int q = 0; q <= m; q++) {                         // for q = 0 to m
            for (int c = 0; c < sigma.length(); c++) {         // for each a in Sigma
                String w = p.substring(0, q) + sigma.charAt(c);
                int k = Math.min(m + 1, q + 2);
                do { k--; st.suffixChecks++; } while (!w.endsWith(p.substring(0, k)));  // until P_k is a suffix of P_q a
                delta[q][c] = k;
            }
        }
        return delta;
    }

    /** CLRS FINITE-AUTOMATON-MATCHER: every valid shift (0-based). */
    public static List<Integer> matcher(String t, int[][] delta, String sigma, int m, Stats st) {
        List<Integer> shifts = new ArrayList<>();
        if (m == 0) { for (int s = 0; s <= t.length(); s++) shifts.add(s); return shifts; }
        int q = 0;
        for (int i = 0; i < t.length(); i++) {                // for i = 1 to n
            q = delta[q][sigma.indexOf(t.charAt(i))];          // q = delta(q, T[i])
            st.transitions++;
            if (q == m) shifts.add(i - m + 1);                 // pattern occurs with shift i - m
        }
        return shifts;
    }

    public static List<Integer> match(String t, String p, String sigma) {
        Stats st = new Stats();
        return matcher(t, transitionFunction(p, sigma, st), sigma, p.length(), st);
    }

    public static void main(String[] args) throws IOException {
        Path dir = Path.of(args.length > 0 ? args[0] : "../data");
        String sigma = "", p = "";
        for (String line : Files.readAllLines(dir.resolve("signature.txt"))) {
            if (line.isBlank() || line.startsWith("#")) continue;
            String[] kv = line.split("=", 2);
            if (kv[0].strip().equals("alphabet")) sigma = kv[1].strip();
            if (kv[0].strip().equals("pattern")) p = kv[1].strip();
        }
        List<String> times = new ArrayList<>();
        StringBuilder t = new StringBuilder();
        List<String> lines = Files.readAllLines(dir.resolve("auth_log.csv"));
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",");
            times.add(f[0]);
            t.append(f[1].strip());
        }
        Stats st = new Stats();
        int[][] delta = transitionFunction(p, sigma, st);
        System.out.println("Signature " + p + " over {" + String.join(",", sigma.split("")) + "}; events " + t + " (n=" + t.length() + ")");
        for (int q = 0; q <= p.length(); q++) {
            StringBuilder row = new StringBuilder("delta(" + q + ")");
            for (int c = 0; c < sigma.length(); c++) row.append(" ").append(sigma.charAt(c)).append("->").append(delta[q][c]);
            System.out.println(row);
        }
        List<Integer> shifts = matcher(t.toString(), delta, sigma, p.length(), st);
        List<String> alerts = new ArrayList<>();
        for (int s : shifts) alerts.add(times.get(s + p.length() - 1));
        System.out.println("Matches at shifts " + shifts + "  Alerts at " + String.join(", ", alerts));
        System.out.println("Suffix checks: " + st.suffixChecks + "  Transitions: " + st.transitions);
    }
}
