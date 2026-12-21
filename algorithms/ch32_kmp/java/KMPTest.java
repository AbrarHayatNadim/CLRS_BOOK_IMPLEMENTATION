import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java KMPTest */
public final class KMPTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    static List<Integer> brute(String t, String p) {
        List<Integer> out = new ArrayList<>();
        for (int i = t.indexOf(p); i != -1; i = t.indexOf(p, i + 1)) out.add(i);
        return out;
    }

    public static void main(String[] args) throws Exception {
        check(KMP.match("", "U").isEmpty(), "empty text");
        check(KMP.match("U", "U").equals(List.of(0)), "single");
        check(KMP.match("aaaa", "aa").equals(List.of(0, 1, 2)), "overlapping");
        int[] pi = KMP.prefixFunction("ababaca", new KMP.Stats());
        check(Arrays.equals(Arrays.copyOfRange(pi, 1, 8), new int[] { 0, 0, 1, 2, 3, 0, 1 }), "CLRS prefix function");
        Random rng = new Random(32);
        String[] sig = { "ab", "abc", "acgt", "UD" };
        for (int it = 0; it < 500; it++) {
            String a = sig[rng.nextInt(4)];
            StringBuilder t = new StringBuilder(), p = new StringBuilder();
            int n = rng.nextInt(41), m = 1 + rng.nextInt(6);
            for (int i = 0; i < n; i++) t.append(a.charAt(rng.nextInt(a.length())));
            for (int i = 0; i < m; i++) p.append(a.charAt(rng.nextInt(a.length())));
            KMP.Stats st = new KMP.Stats();
            check(KMP.match(t.toString(), p.toString(), KMP.prefixFunction(p.toString(), new KMP.Stats()), st)
                    .equals(brute(t.toString(), p.toString())), "random " + it);
            check(st.fallbacks <= n, "amortized " + it);
        }
        KMP.Stats st = new KMP.Stats();
        int[] fp = KMP.prefixFunction("UDUDU", st);
        check(Arrays.equals(Arrays.copyOfRange(fp, 1, 6), new int[] { 0, 0, 1, 2, 3 }), "flap pi");
        check(KMP.match("UUDUDUDUUUDUDUUDDU", "UDUDU", fp, st).equals(List.of(1, 3, 9)), "flap shifts");
        check(st.comparisons == 42 && st.fallbacks == 10, "flap counts");
        System.out.println("All " + passed + " checks passed.");
    }
}
