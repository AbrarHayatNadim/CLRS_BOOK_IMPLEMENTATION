import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java GaleShapleyTest */
public final class GaleShapleyTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    static int[] perm(Random rng, int n) {
        List<Integer> l = new ArrayList<>();
        for (int i = 0; i < n; i++) l.add(i);
        Collections.shuffle(l, rng);
        return l.stream().mapToInt(Integer::intValue).toArray();
    }

    /** All permutations of 0..n-1 that are stable matchings. */
    static void stable(int[][] pp, int[][] pr, int[] cur, int k, boolean[] used, List<int[]> out) {
        int n = pp.length;
        if (k == n) { if (GaleShapley.blockingPairs(pp, pr, cur) == 0) out.add(cur.clone()); return; }
        for (int h = 0; h < n; h++) if (!used[h]) { used[h] = true; cur[k] = h; stable(pp, pr, cur, k + 1, used, out); used[h] = false; }
    }

    public static void main(String[] args) throws Exception {
        check(GaleShapley.galeShapley(new int[0][], new int[0][]).partner().length == 0, "empty");
        check(GaleShapley.galeShapley(new int[][] { { 0 } }, new int[][] { { 0 } }).partner()[0] == 0, "one pair");

        Random rng = new Random(4);
        for (int trial = 0; trial < 300; trial++) {
            int n = 1 + rng.nextInt(6);
            int[][] pp = new int[n][], pr = new int[n][];
            for (int i = 0; i < n; i++) { pp[i] = perm(rng, n); pr[i] = perm(rng, n); }
            GaleShapley.Result r = GaleShapley.galeShapley(pp, pr);
            boolean[] seen = new boolean[n];
            boolean perfect = true;
            for (int h : r.partner()) { perfect &= h >= 0 && !seen[h]; if (h >= 0) seen[h] = true; }
            check(perfect, "perfect matching " + trial);
            check(GaleShapley.blockingPairs(pp, pr, r.partner()) == 0, "stable " + trial);
            check(r.proposals() <= n * n, "at most n^2 proposals " + trial);
            List<int[]> all = new ArrayList<>();
            stable(pp, pr, new int[n], 0, new boolean[n], all);
            boolean optimal = true;
            for (int p = 0; p < n; p++)
                for (int[] m : all) optimal &= GaleShapley.indexOf(pp[p], r.partner()[p]) <= GaleShapley.indexOf(pp[p], m[p]);
            check(optimal, "proposer-optimal " + trial);
        }

        GaleShapley.Instance in = GaleShapley.load(Path.of("../data/preferences.csv"));
        GaleShapley.Result r = GaleShapley.galeShapley(in.prefRes(), in.prefHosp());
        StringBuilder sb = new StringBuilder();
        for (int h : r.partner()) sb.append(in.hospitals().get(h)).append(' ');
        check(sb.toString().equals("HKL HSA HPP HQE HUSM "), "residents matching");
        check(r.proposals() == 10, "ten proposals");
        long sw = r.events().stream().filter(e -> e.startsWith("switch")).count();
        long rj = r.events().stream().filter(e -> e.startsWith("reject")).count();
        check(sw == 3 && rj == 2, "3 switches, 2 rejections");
        System.out.println("All " + passed + " checks passed.");
    }
}
