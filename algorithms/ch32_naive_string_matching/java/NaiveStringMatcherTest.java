import java.util.ArrayList;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java NaiveStringMatcherTest */
public final class NaiveStringMatcherTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    static List<Integer> brute(String t, String p) {
        List<Integer> out = new ArrayList<>();
        for (int i = t.indexOf(p); i != -1; i = t.indexOf(p, i + 1)) out.add(i);
        return out;
    }

    static List<Integer> run(String t, String p) { return NaiveStringMatcher.match(t, p, new NaiveStringMatcher.Stats()); }

    public static void main(String[] args) throws Exception {
        check(run("", "A").isEmpty(), "empty text");
        check(run("A", "A").equals(List.of(0)), "single");
        check(run("AB", "ABC").isEmpty(), "pattern longer");
        check(run("AAAA", "AA").equals(List.of(0, 1, 2)), "overlapping");
        Random rng = new Random(32);
        String[] sig = { "ab", "abc", "acgt" };
        for (int it = 0; it < 400; it++) {
            String a = sig[rng.nextInt(3)];
            StringBuilder t = new StringBuilder(), p = new StringBuilder();
            int n = rng.nextInt(31), m = 1 + rng.nextInt(4);
            for (int i = 0; i < n; i++) t.append(a.charAt(rng.nextInt(a.length())));
            for (int i = 0; i < m; i++) p.append(a.charAt(rng.nextInt(a.length())));
            check(run(t.toString(), p.toString()).equals(brute(t.toString(), p.toString())), "random " + it);
        }
        NaiveStringMatcher.Stats w = new NaiveStringMatcher.Stats();
        NaiveStringMatcher.match("aaaaaaaaaaaa", "aaab", w);
        check(w.comparisons == 36, "worst case (n-m+1)m");
        NaiveStringMatcher.Stats st = new NaiveStringMatcher.Stats();
        check(NaiveStringMatcher.match("GOOGLE GIFT CARD", "GIFT", st).equals(List.of(7)), "TXN02");
        check(NaiveStringMatcher.match("STEAM GIFT GIFT", "GIFT", st).equals(List.of(6, 11)), "TXN04");
        check(NaiveStringMatcher.match("AEON GIFTSHOP", "GIFT", st).equals(List.of(5)), "TXN05");
        System.out.println("All " + passed + " checks passed.");
    }
}
