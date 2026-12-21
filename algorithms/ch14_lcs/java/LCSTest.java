import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java LCSTest */
public final class LCSTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    static List<Character> chars(String s) {
        List<Character> out = new ArrayList<>();
        for (char ch : s.toCharArray()) out.add(ch);
        return out;
    }

    static <T> boolean isSubsequence(List<T> s, List<T> t) {
        int k = 0;
        for (T v : t) if (k < s.size() && s.get(k).equals(v)) k++;
        return k == s.size();
    }

    /** Longest subsequence of X (enumerating all 2^m masks) that is also a subsequence of Y. */
    static <T> int bruteForce(List<T> x, List<T> y) {
        int best = 0;
        for (int mask = 0; mask < (1 << x.size()); mask++) {
            List<T> s = new ArrayList<>();
            for (int i = 0; i < x.size(); i++) if ((mask >> i & 1) == 1) s.add(x.get(i));
            if (s.size() > best && isSubsequence(s, y)) best = s.size();
        }
        return best;
    }

    public static void main(String[] args) throws Exception {
        check(LCS.lcs(chars(""), chars("")).isEmpty(), "empty");
        check(LCS.lcs(chars("ABC"), chars("")).isEmpty(), "one empty");
        check(LCS.lcs(chars("AAA"), chars("AA")).size() == 2, "duplicates");
        check(LCS.lcs(chars("ABCBDAB"), chars("BDCABA")).equals(chars("BCBA")), "CLRS example");
        Random rng = new Random(14);
        String alpha = "ACGT";
        for (int t = 0; t < 400; t++) {
            StringBuilder a = new StringBuilder(), b = new StringBuilder();
            for (int i = rng.nextInt(10); i > 0; i--) a.append(alpha.charAt(rng.nextInt(4)));
            for (int i = rng.nextInt(10); i > 0; i--) b.append(alpha.charAt(rng.nextInt(4)));
            List<Character> x = chars(a.toString()), y = chars(b.toString());
            LCS.Tables tb = LCS.lcsLength(x, y);
            List<Character> got = LCS.printLcs(tb.b(), x, x.size(), y.size());
            int want = bruteForce(x, y);
            check(tb.c()[x.size()][y.size()] == want && got.size() == want, "length t=" + t);
            check(isSubsequence(got, x) && isSubsequence(got, y), "common t=" + t);
        }
        for (int t = 0; t < 200; t++) {
            List<String> x = new ArrayList<>(), y = new ArrayList<>();
            for (int i = rng.nextInt(9); i > 0; i--) x.add(String.valueOf((char) ('a' + rng.nextInt(5))));
            for (int i = rng.nextInt(9); i > 0; i--) y.add(String.valueOf((char) ('a' + rng.nextInt(5))));
            List<String> oldV = new ArrayList<>(), newV = new ArrayList<>();
            for (String op : LCS.diff(x, y)) {
                if (op.charAt(0) != '+') oldV.add(op.substring(1));
                if (op.charAt(0) != '-') newV.add(op.substring(1));
            }
            check(oldV.equals(x) && newV.equals(y), "diff rebuilds t=" + t);
        }
        List<String> x = LCS.load(Path.of("../data/contract_v1.txt")), y = LCS.load(Path.of("../data/contract_v2.txt"));
        check(LCS.lcs(x, y).equals(List.of("Parties", "Term", "Liability", "Law", "Signing")), "contract lcs");
        check(String.join(" ", LCS.diff(x, y)).equals("=Parties +Fees =Term +Privacy -Fees =Liability +Disputes =Law =Signing"),
                "contract diff");
        System.out.println("All " + passed + " checks passed.");
    }
}
