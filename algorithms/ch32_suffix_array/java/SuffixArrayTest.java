import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java SuffixArrayTest */
public final class SuffixArrayTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    static int[] bruteSa(String t) {
        Integer[] idx = new Integer[t.length()];
        for (int i = 0; i < idx.length; i++) idx[i] = i;
        Arrays.sort(idx, (a, b) -> t.substring(a).compareTo(t.substring(b)));
        return Arrays.stream(idx).mapToInt(Integer::intValue).toArray();
    }

    static int[] bruteLcp(String t, int[] sa) {
        int[] out = new int[sa.length];
        for (int k = 1; k < sa.length; k++) {
            int l = 0;
            while (sa[k - 1] + l < t.length() && sa[k] + l < t.length() && t.charAt(sa[k - 1] + l) == t.charAt(sa[k] + l)) l++;
            out[k] = l;
        }
        return out;
    }

    static List<Integer> bruteFind(String t, String p) {
        List<Integer> out = new ArrayList<>();
        for (int i = t.indexOf(p); i != -1; i = t.indexOf(p, i + 1)) out.add(i);
        return out;
    }

    public static void main(String[] args) throws Exception {
        SuffixArray.Stats z = new SuffixArray.Stats();
        check(SuffixArray.suffixArray("", z).length == 0, "empty");
        check(Arrays.equals(SuffixArray.suffixArray("AAAA", z), new int[] { 3, 2, 1, 0 }), "repeated letter");
        int[] b = SuffixArray.suffixArray("banana", z);
        check(Arrays.equals(b, new int[] { 5, 3, 1, 0, 4, 2 }), "banana SA");
        check(Arrays.equals(SuffixArray.lcp("banana", b, z), new int[] { 0, 1, 3, 0, 0, 2 }), "banana LCP");
        Random rng = new Random(32);
        String[] sig = { "ab", "abc", "ACGT" };
        for (int it = 0; it < 400; it++) {
            String a = sig[rng.nextInt(3)];
            StringBuilder t = new StringBuilder(), p = new StringBuilder();
            int n = 1 + rng.nextInt(40), m = 1 + rng.nextInt(3);
            for (int i = 0; i < n; i++) t.append(a.charAt(rng.nextInt(a.length())));
            for (int i = 0; i < m; i++) p.append(a.charAt(rng.nextInt(a.length())));
            String s = t.toString();
            int[] sa = SuffixArray.suffixArray(s, z);
            check(Arrays.equals(sa, bruteSa(s)), "SA " + it);
            check(Arrays.equals(SuffixArray.lcp(s, sa, z), bruteLcp(s, sa)), "LCP " + it);
            check(SuffixArray.find(s, sa, p.toString()).equals(bruteFind(s, p.toString())), "find " + it);
        }
        SuffixArray.Stats st = new SuffixArray.Stats();
        String read = "ACGTTGCACGTA";
        int[] sa = SuffixArray.suffixArray(read, st), lcp = SuffixArray.lcp(read, sa, st);
        check(Arrays.equals(sa, new int[] { 11, 7, 0, 6, 8, 1, 5, 9, 2, 10, 4, 3 }), "read SA");
        check(Arrays.equals(lcp, new int[] { 0, 1, 4, 0, 1, 3, 0, 1, 2, 0, 1, 1 }), "read LCP");
        check(SuffixArray.longestRepeat(read, sa, lcp).equals("ACGT"), "longest repeat");
        check(SuffixArray.find(read, sa, "CG").equals(List.of(1, 8)), "motif CG");
        check(st.rounds == 4 && st.lcpComparisons == 18, "read counts");
        System.out.println("All " + passed + " checks passed.");
    }
}
