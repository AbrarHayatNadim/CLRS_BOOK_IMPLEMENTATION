import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java ActivitySelectionTest */
public final class ActivitySelectionTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    /** Largest compatible subset by trying all 2^n subsets. */
    static int bruteForce(int[] s, int[] f) {
        int n = s.length, best = 0;
        for (int mask = 0; mask < (1 << n); mask++) {
            boolean ok = true;
            for (int i = 0; i < n && ok; i++) for (int j = i + 1; j < n && ok; j++)
                if ((mask >> i & 1) == 1 && (mask >> j & 1) == 1 && s[i] < f[j] && s[j] < f[i]) ok = false;
            if (ok) best = Math.max(best, Integer.bitCount(mask));
        }
        return best;
    }

    public static void main(String[] args) throws Exception {
        check(ActivitySelection.greedySelector(new int[0], new int[0]).isEmpty(), "empty");
        check(ActivitySelection.greedySelector(new int[] {0, 2, 4}, new int[] {2, 4, 6}).size() == 3, "touching");
        check(ActivitySelection.greedySelector(new int[] {0, 0, 0}, new int[] {3, 3, 3}).size() == 1, "identical");
        int[] cs = {1, 3, 0, 5, 3, 5, 6, 7, 8, 2, 12}, cf = {4, 5, 6, 7, 9, 9, 10, 11, 12, 14, 16};
        check(ActivitySelection.greedySelector(cs, cf).equals(List.of(0, 3, 7, 10)), "CLRS example greedy");
        check(ActivitySelection.recursiveSelector(cs, cf, -1, cs.length).equals(List.of(0, 3, 7, 10)), "CLRS example recursive");
        Random rng = new Random(15);
        for (int t = 0; t < 200; t++) {
            int n = rng.nextInt(11);
            List<ActivitySelection.Activity> acts = new ArrayList<>();
            for (int i = 0; i < n; i++) { int st = rng.nextInt(21); acts.add(new ActivitySelection.Activity("a" + i, "x", st, st + 1 + rng.nextInt(6))); }
            List<ActivitySelection.Activity> srt = ActivitySelection.sortByFinish(acts);
            int[] s = new int[n], f = new int[n];
            for (int i = 0; i < n; i++) { s[i] = srt.get(i).start(); f[i] = srt.get(i).finish(); }
            List<Integer> g = ActivitySelection.greedySelector(s, f);
            check(g.equals(ActivitySelection.recursiveSelector(s, f, -1, n)), "greedy == recursive " + t);
            check(g.size() == bruteForce(s, f), "optimal vs brute force " + t);
        }
        List<ActivitySelection.Activity> chosen = ActivitySelection.solve(ActivitySelection.load(Path.of("../data/theatre_requests.csv")));
        check(String.join(",", chosen.stream().map(ActivitySelection.Activity::id).toList()).equals("R2,R4,R7,R8,R9"), "theatre picks");
        check(chosen.stream().mapToInt(a -> a.finish() - a.start()).sum() == 315, "theatre minutes");
        System.out.println("All " + passed + " checks passed.");
    }
}
