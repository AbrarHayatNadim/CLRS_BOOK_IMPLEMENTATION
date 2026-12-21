import java.util.ArrayList;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java FiniteAutomatonMatcherTest */
public final class FiniteAutomatonMatcherTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    static List<Integer> brute(String t, String p) {
        List<Integer> out = new ArrayList<>();
        for (int i = t.indexOf(p); i != -1; i = t.indexOf(p, i + 1)) out.add(i);
        return out;
    }

    public static void main(String[] args) throws Exception {
        check(FiniteAutomatonMatcher.match("", "a", "ab").isEmpty(), "empty text");
        check(FiniteAutomatonMatcher.match("a", "a", "ab").equals(List.of(0)), "single");
        check(FiniteAutomatonMatcher.match("aaaa", "aa", "ab").equals(List.of(0, 1, 2)), "overlapping");
        int[][] d = FiniteAutomatonMatcher.transitionFunction("ababaca", "abc", new FiniteAutomatonMatcher.Stats());
        int[] colA = { 1, 1, 3, 1, 5, 1, 7, 1 };
        for (int q = 0; q < 8; q++) check(d[q][0] == colA[q], "CLRS automaton delta(" + q + ",a)");
        check(d[7][1] == 2 && d[5][2] == 6, "CLRS automaton b/c");
        Random rng = new Random(32);
        String[] sig = { "ab", "abc", "acgt" };
        for (int it = 0; it < 400; it++) {
            String a = sig[rng.nextInt(3)];
            StringBuilder t = new StringBuilder(), p = new StringBuilder();
            int n = rng.nextInt(31), m = 1 + rng.nextInt(5);
            for (int i = 0; i < n; i++) t.append(a.charAt(rng.nextInt(a.length())));
            for (int i = 0; i < m; i++) p.append(a.charAt(rng.nextInt(a.length())));
            check(FiniteAutomatonMatcher.match(t.toString(), p.toString(), a).equals(brute(t.toString(), p.toString())), "random " + it);
        }
        FiniteAutomatonMatcher.Stats st = new FiniteAutomatonMatcher.Stats();
        int[][] dl = FiniteAutomatonMatcher.transitionFunction("FFFS", "FSL", st);
        check(dl[3][0] == 3 && dl[3][1] == 4 && dl[4][0] == 1, "login automaton");
        check(FiniteAutomatonMatcher.matcher("SFFSFFFFSLFFFSL", dl, "FSL", 4, st).equals(List.of(5, 10)), "login matches");
        check(st.suffixChecks == 43 && st.transitions == 15, "login counts");
        System.out.println("All " + passed + " checks passed.");
    }
}
