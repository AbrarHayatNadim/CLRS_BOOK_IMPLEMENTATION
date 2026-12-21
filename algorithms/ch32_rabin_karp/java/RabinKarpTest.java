import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java RabinKarpTest */
public final class RabinKarpTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    static List<Integer> brute(String t, String p) {
        List<Integer> out = new ArrayList<>();
        for (int i = t.indexOf(p); i != -1; i = t.indexOf(p, i + 1)) out.add(i);
        return out;
    }

    public static void main(String[] args) throws Exception {
        check(RabinKarp.match("", "1", 10, 13, new RabinKarp.Stats()).isEmpty(), "empty text");
        check(RabinKarp.match("7", "7", 10, 13, new RabinKarp.Stats()).equals(List.of(0)), "single");
        check(RabinKarp.match("1111", "11", 10, 13, new RabinKarp.Stats()).equals(List.of(0, 1, 2)), "overlapping");
        RabinKarp.Stats c = new RabinKarp.Stats();
        check(RabinKarp.match("2359023141526739921", "31415", 10, 13, c).equals(List.of(6)), "CLRS example");
        check(c.spurious.equals(List.of(12)), "CLRS spurious hit");
        Random rng = new Random(32);
        String[] sig = { "01", "012", "acgt", "ab" };
        long[] qDig = { 7, 13, 101 }, qChr = { 5, 13, 1000003 };
        for (int it = 0; it < 500; it++) {
            String a = sig[rng.nextInt(4)];
            StringBuilder t = new StringBuilder(), p = new StringBuilder();
            int n = rng.nextInt(31), m = 1 + rng.nextInt(5);
            for (int i = 0; i < n; i++) t.append(a.charAt(rng.nextInt(a.length())));
            for (int i = 0; i < m; i++) p.append(a.charAt(rng.nextInt(a.length())));
            boolean dig = a.charAt(0) == '0';
            long d = dig ? 10 : 256, q = dig ? qDig[rng.nextInt(3)] : qChr[rng.nextInt(3)];
            RabinKarp.Stats st = new RabinKarp.Stats();
            List<Integer> got = RabinKarp.match(t.toString(), p.toString(), d, q, st), exp = brute(t.toString(), p.toString());
            check(got.equals(exp), "random " + it);
            check(st.hashHits == exp.size() + st.spurious.size(), "hits " + it);
        }
        Map<String, String> cfg = RabinKarp.load(Path.of("../data/reference_scan.txt"));
        RabinKarp.Stats st = new RabinKarp.Stats();
        check(RabinKarp.match(cfg.get("text"), cfg.get("pattern"), 10, 13, st).equals(List.of(8)), "scan matches");
        check(st.spurious.equals(List.of(4, 6)) && st.hashHits == 3 && st.comparisons == 7, "scan counts");
        System.out.println("All " + passed + " checks passed.");
    }
}
