import java.nio.file.Path;
import java.util.List;

/** Dependency-free tests. Run: javac *.java && java HiringProblemTest */
public final class HiringProblemTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    static long fact(int n) { long f = 1; for (int i = 2; i <= n; i++) f *= i; return f; }

    /** Sum of hires over all permutations of 0..n-1 (Heap's algorithm). */
    static long allHires(int[] a, int k) {
        if (k == 1) return HiringProblem.hireAssistant(a).hires();
        long s = 0;
        for (int i = 0; i < k; i++) {
            s += allHires(a, k - 1);
            int j = (k % 2 == 0) ? i : 0;
            int t = a[j]; a[j] = a[k - 1]; a[k - 1] = t;
        }
        return s;
    }

    public static void main(String[] args) throws Exception {
        HiringProblem.LCG g = new HiringProblem.LCG(7);
        int[] want = { 8, 1, 3, 3, 5, 9, 4, 4 };
        boolean same = true;
        for (int w : want) same &= g.randint(0, 9) == w;
        check(same, "LCG sequence matches Python");
        check(Long.toUnsignedString(g.state).equals("5940934178883179151"), "LCG state matches Python");

        check(HiringProblem.hireAssistant(new int[0]).hires() == 0, "empty");
        check(HiringProblem.hireAssistant(new int[] { 5 }).hired().equals(List.of(0)), "one");
        check(HiringProblem.hireAssistant(new int[] { 5, 5, 5 }).hires() == 1, "ties not hired");
        check(HiringProblem.hireAssistant(new int[] { 1, 2, 3, 4 }).hires() == 4, "worst case");
        check(HiringProblem.hireAssistant(new int[] { 4, 3, 2, 1 }).hires() == 1, "best case");

        // n! * H_n = unsigned Stirling number [n+1, 2]: sum of hires over all orders
        long[] stirling = { 0, 1, 3, 11, 50, 274, 1764, 13068 };
        for (int n = 1; n <= 7; n++) {
            int[] a = new int[n];
            for (int i = 0; i < n; i++) a[i] = i;
            check(allHires(a, n) == stirling[n], "exact expectation n=" + n + " (sum/n! = H_n)");
        }
        HiringProblem.LCG r3 = new HiringProblem.LCG(3);
        for (int n = 0; n < 10; n++) {
            int[] a = new int[n];
            for (int i = 0; i < n; i++) a[i] = i;
            HiringProblem.randomlyPermute(a, r3);
            int[] c = a.clone();
            java.util.Arrays.sort(c);
            boolean ok = true;
            for (int i = 0; i < n; i++) ok &= c[i] == i;
            check(ok, "permute keeps items n=" + n);
        }
        check(HiringProblem.fixed4(27132, 10000).equals("2.7132") && HiringProblem.fixed4(1, 3).equals("0.3333")
                && HiringProblem.fixed4(2, 3).equals("0.6667"), "fixed4");

        List<HiringProblem.Candidate> c = HiringProblem.load(Path.of("../data/candidates.csv"));
        int[] scores = c.stream().mapToInt(HiringProblem.Candidate::score).toArray();
        HiringProblem.Result r = HiringProblem.hireAssistant(scores);
        check(r.hires() == 6 && r.cost() == 19600, "agency order");
        HiringProblem.LCG rng = new HiringProblem.LCG(HiringProblem.SEED);
        int[] order = new int[scores.length];
        HiringProblem.Result rr = HiringProblem.randomizedHireAssistant(scores, rng, order);
        check(java.util.Arrays.equals(order, new int[] { 6, 5, 1, 7, 3, 4, 2, 0 }), "shuffled order");
        check(rr.hires() == 3 && rr.cost() == 10600, "shuffled hires");
        long[] sim = HiringProblem.simulate(8, 10000, rng);
        check(HiringProblem.fixed4(sim[0], 10000).equals("2.7132"), "simulation average");
        check(java.util.Arrays.equals(java.util.Arrays.copyOfRange(sim, 1, 9), new long[] { 1235, 3315, 3226, 1623, 514, 82, 5, 0 }), "histogram");
        System.out.println("All " + passed + " checks passed.");
    }
}
