import java.nio.file.Path;
import java.util.List;

/** Dependency-free tests. Run: javac *.java && java OnlineHiringTest */
public final class OnlineHiringTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    static boolean throwsIAE(Runnable r) { try { r.run(); return false; } catch (IllegalArgumentException e) { return true; } }

    static long[] wins = new long[0];
    static long total = 0;

    /** Brute force over all permutations (Heap's algorithm), counting wins for every k. */
    static void heap(int[] a, int m) {
        if (m == 1) {
            total++;
            for (int k = 0; k < a.length; k++) if (a[OnlineHiring.onlineMaximum(k, a)] == a.length - 1) wins[k]++;
            return;
        }
        for (int i = 0; i < m; i++) {
            heap(a, m - 1);
            int j = (m % 2 == 0) ? i : 0;
            int t = a[j]; a[j] = a[m - 1]; a[m - 1] = t;
        }
    }

    public static void main(String[] args) throws Exception {
        OnlineHiring.LCG g = new OnlineHiring.LCG(7);
        int[] want = { 8, 1, 3, 3, 5, 9, 4, 4 };
        boolean same = true;
        for (int w : want) same &= g.randint(0, 9) == w;
        check(same, "LCG sequence matches Python");
        check(Long.toUnsignedString(g.state).equals("5940934178883179151"), "LCG state matches Python");

        check(OnlineHiring.onlineMaximum(0, new int[] { 5 }) == 0, "one");
        check(OnlineHiring.onlineMaximum(0, new int[] { 1, 9, 3 }) == 0, "k = 0 takes first");
        check(OnlineHiring.onlineMaximum(2, new int[] { 9, 1, 3, 2 }) == 3, "forced last");
        check(OnlineHiring.onlineMaximum(1, new int[] { 4, 4, 5 }) == 2, "ties not better");
        check(throwsIAE(() -> OnlineHiring.onlineMaximum(0, new int[0])), "empty");
        check(throwsIAE(() -> OnlineHiring.onlineMaximum(3, new int[] { 1, 2, 3 })), "k too big");

        for (int n = 1; n <= 6; n++) {
            wins = new long[n]; total = 0;
            int[] a = new int[n];
            for (int i = 0; i < n; i++) a[i] = i;
            heap(a, n);
            for (int k = 0; k < n; k++)
                check(Math.abs((double) wins[k] / total - OnlineHiring.successProbability(k, n)) < 1e-12, "formula n=" + n + " k=" + k);
        }
        check(OnlineHiring.bestK(10) == 3 && OnlineHiring.bestK(100) == 36, "k = n/e");

        List<OnlineHiring.Offer> offers = OnlineHiring.load(Path.of("../data/offers.csv"));
        int[] rents = offers.stream().mapToInt(OnlineHiring.Offer::rent).toArray();
        int i = OnlineHiring.onlineMaximum(OnlineHiring.bestK(rents.length), rents);
        check(i == 5 && rents[i] == 2600, "accepted offer");
        long[] w = OnlineHiring.simulate(10, 10000, new OnlineHiring.LCG(OnlineHiring.SEED));
        String[] exp = { "0.1004", "0.2823", "0.3678", "0.3997", "0.4012", "0.3740", "0.3317", "0.2598", "0.1822", "0.0995" };
        boolean ok = true;
        for (int k = 0; k < 10; k++) ok &= OnlineHiring.fixed4(w[k], 10000).equals(exp[k]);
        check(ok, "simulated success rates match Python");
        System.out.println("All " + passed + " checks passed.");
    }
}
