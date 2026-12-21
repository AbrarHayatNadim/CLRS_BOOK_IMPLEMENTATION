import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * Rabin-Karp matching (CLRS 4th ed., Section 32.2): an anti-mule filter scans the digit
 * stream of a transfer reference for a blacklisted account fragment. Rolling hash mod q;
 * characters are compared only on a hash hit, and spurious hits are recorded.
 *
 * Run: javac RabinKarp.java && java RabinKarp ../data/reference_scan.txt
 */
public final class RabinKarp {
    public static final class Stats {
        public long hashHits, comparisons;
        public List<Integer> spurious = new ArrayList<>();
        public long p, t0, h;
    }

    private RabinKarp() { }

    static int value(char c) { return (c >= '0' && c <= '9') ? c - '0' : c; }

    /** CLRS RABIN-KARP-MATCHER: every valid shift (0-based), overlaps included. */
    public static List<Integer> match(String t, String pat, long d, long q, Stats st) {
        int n = t.length(), m = pat.length();
        List<Integer> shifts = new ArrayList<>();
        if (m == 0) { for (int s = 0; s <= n; s++) shifts.add(s); return shifts; }
        if (m > n) return shifts;
        long h = 1;
        for (int i = 0; i < m - 1; i++) h = (h * d) % q;          // h = d^(m-1) mod q
        long p = 0, ts = 0;
        for (int i = 0; i < m; i++) {                             // preprocessing (Horner)
            p = (d * p + value(pat.charAt(i))) % q;
            ts = (d * ts + value(t.charAt(i))) % q;
        }
        st.p = p; st.t0 = ts; st.h = h;
        for (int s = 0; s <= n - m; s++) {                        // for s = 0 to n - m
            if (p == ts) {                                         // hash hit: verify
                st.hashHits++;
                int k = 0;
                while (k < m) {
                    st.comparisons++;
                    if (t.charAt(s + k) != pat.charAt(k)) break;
                    k++;
                }
                if (k == m) shifts.add(s); else st.spurious.add(s);
            }
            if (s < n - m)                                         // rolling update
                ts = Math.floorMod(d * (ts - value(t.charAt(s)) * h) + value(t.charAt(s + m)), q);
        }
        return shifts;
    }

    static Map<String, String> load(Path p) throws IOException {
        Map<String, String> cfg = new HashMap<>();
        for (String line : Files.readAllLines(p)) {
            if (line.isBlank() || line.startsWith("#")) continue;
            String[] kv = line.split("=", 2);
            cfg.put(kv[0].strip(), kv[1].strip());
        }
        return cfg;
    }

    public static void main(String[] args) throws IOException {
        Map<String, String> cfg = load(Path.of(args.length > 0 ? args[0] : "../data/reference_scan.txt"));
        String t = cfg.get("text"), pat = cfg.get("pattern");
        long d = Long.parseLong(cfg.get("radix")), q = Long.parseLong(cfg.get("modulus"));
        Stats st = new Stats();
        List<Integer> shifts = match(t, pat, d, q, st);
        System.out.println("Pattern " + pat + " in " + t + " (n=" + t.length() + ", m=" + pat.length() + ", d=" + d + ", q=" + q + ")");
        System.out.println("h = " + st.h + "  p mod q = " + st.p + "  t0 mod q = " + st.t0);
        System.out.println("Matches at shifts " + shifts + "  Spurious hits at shifts " + st.spurious);
        System.out.println("Hash hits: " + st.hashHits + "  Character comparisons: " + st.comparisons);
    }
}
