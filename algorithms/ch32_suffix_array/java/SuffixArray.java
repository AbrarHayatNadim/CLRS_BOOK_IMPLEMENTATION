import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * Suffix array and LCP array (CLRS 4th ed., Section 32.5): index a short DNA read, find its
 * longest repeated motif and look motifs up by binary search.
 * COMPUTE-SUFFIX-ARRAY uses prefix doubling with MAKE-RANKS; COMPUTE-LCP is the linear-time method.
 *
 * Run: javac SuffixArray.java && java SuffixArray ../data/dna_read.txt
 */
public final class SuffixArray {
    public static final class Stats { public long rounds, lcpComparisons; }

    private SuffixArray() { }

    static final Comparator<int[]> BY_PAIR = Comparator.<int[]>comparingInt(e -> e[0]).thenComparingInt(e -> e[1]);

    /** CLRS MAKE-RANKS: equal (left, right) pairs share a rank; ranks start at 1. */
    static void makeRanks(int[][] sr, int[] rank, int n) {
        int r = 1;
        rank[sr[0][2]] = r;
        for (int i = 1; i < n; i++) {
            if (sr[i][0] != sr[i - 1][0] || sr[i][1] != sr[i - 1][1]) r++;
            rank[sr[i][2]] = r;
        }
    }

    /** CLRS COMPUTE-SUFFIX-ARRAY by prefix doubling. */
    public static int[] suffixArray(String t, Stats st) {
        int n = t.length();
        if (n == 0) return new int[0];
        int[][] sr = new int[n][];
        for (int i = 0; i < n; i++)                               // (left, right, index)
            sr[i] = new int[] { t.charAt(i), i + 1 < n ? t.charAt(i + 1) : 0, i };
        Arrays.sort(sr, BY_PAIR);                                  // sort by first two characters
        st.rounds++;
        int[] rank = new int[n];
        for (int l = 2; l < n; l *= 2) {                          // while l < n ... l = 2l
            makeRanks(sr, rank, n);
            for (int[] e : sr) {
                e[0] = rank[e[2]];
                int j = e[2] + l;
                e[1] = j < n ? rank[j] : 0;
            }
            Arrays.sort(sr, BY_PAIR);
            st.rounds++;
        }
        int[] sa = new int[n];
        for (int i = 0; i < n; i++) sa[i] = sr[i][2];
        return sa;
    }

    /** CLRS COMPUTE-LCP: lcp[k] = LCP of suffixes sa[k-1] and sa[k]; linear time. */
    public static int[] lcp(String t, int[] sa, Stats st) {
        int n = t.length();
        int[] rank = new int[n], lcp = new int[n];
        for (int k = 0; k < n; k++) rank[sa[k]] = k;
        int l = 0;
        for (int i = 0; i < n; i++) {
            if (rank[i] > 0) {
                int j = sa[rank[i] - 1], m = Math.max(i, j);
                while (m + l < n) {
                    st.lcpComparisons++;
                    if (t.charAt(i + l) != t.charAt(j + l)) break;
                    l++;
                }
                lcp[rank[i]] = l;
                if (l > 0) l--;
            } else {
                l = 0;
            }
        }
        return lcp;
    }

    /** All start positions of p, by two binary searches over the sorted suffixes. */
    public static List<Integer> find(String t, int[] sa, String p) {
        int n = sa.length, m = p.length(), lo = 0, hi = n;
        while (lo < hi) {
            int mid = (lo + hi) / 2;
            if (prefix(t, sa[mid], m).compareTo(p) < 0) lo = mid + 1; else hi = mid;
        }
        int start = lo;
        hi = n;
        while (lo < hi) {
            int mid = (lo + hi) / 2;
            if (prefix(t, sa[mid], m).compareTo(p) <= 0) lo = mid + 1; else hi = mid;
        }
        List<Integer> out = new ArrayList<>();
        for (int k = start; k < lo; k++) out.add(sa[k]);
        out.sort(null);
        return out;
    }

    static String prefix(String t, int i, int m) { return t.substring(i, Math.min(t.length(), i + m)); }

    /** Longest substring occurring at least twice (first by SA order on ties). */
    public static String longestRepeat(String t, int[] sa, int[] lcp) {
        int best = 0;
        for (int k = 1; k < lcp.length; k++) if (lcp[k] > lcp[best]) best = k;
        return lcp.length == 0 || lcp[best] == 0 ? "" : t.substring(sa[best], sa[best] + lcp[best]);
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
        Map<String, String> cfg = load(Path.of(args.length > 0 ? args[0] : "../data/dna_read.txt"));
        String t = cfg.get("read"), motif = cfg.get("motif");
        Stats st = new Stats();
        int[] sa = suffixArray(t, st), lcp = lcp(t, sa, st);
        String rep = longestRepeat(t, sa, lcp);
        System.out.println("Read " + t + " (n=" + t.length() + ")");
        System.out.println("SA  = " + Arrays.toString(sa));
        System.out.println("LCP = " + Arrays.toString(lcp));
        System.out.println("Longest repeated motif: " + rep + " (length " + rep.length() + ") at positions " + find(t, sa, rep));
        System.out.println("Motif " + motif + " occurs at positions " + find(t, sa, motif));
        System.out.println("Sorting rounds: " + st.rounds + "  LCP comparisons: " + st.lcpComparisons);
    }
}
