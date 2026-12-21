import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java FractionalKnapsackTest */
public final class FractionalKnapsackTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }
    private static boolean near(double a, double b) { return Math.abs(a - b) < 1e-9; }

    /** Exact LP optimum by vertex enumeration: a whole set S plus at most one partial item. */
    static double lpBruteForce(List<FractionalKnapsack.Item> items, int cap) {
        int n = items.size();
        double best = 0;
        for (int mask = 0; mask < (1 << n); mask++) {
            int w = 0, v = 0;
            for (int i = 0; i < n; i++) if ((mask >> i & 1) == 1) { w += items.get(i).weight(); v += items.get(i).value(); }
            if (w > cap) continue;
            best = Math.max(best, v);
            for (int j = 0; j < n; j++) if ((mask >> j & 1) == 0) {
                double frac = Math.min(1.0, (double) (cap - w) / items.get(j).weight());
                best = Math.max(best, v + frac * items.get(j).value());
            }
        }
        return best;
    }

    public static void main(String[] args) throws Exception {
        check(near(FractionalKnapsack.solve(List.of(), 10).total(), 0), "empty");
        check(near(FractionalKnapsack.solve(List.of(new FractionalKnapsack.Item("a", 4, 8)), 2).total(), 4), "half");
        List<FractionalKnapsack.Item> clrs = List.of(new FractionalKnapsack.Item("1", 10, 60),
                new FractionalKnapsack.Item("2", 20, 100), new FractionalKnapsack.Item("3", 30, 120));
        check(near(FractionalKnapsack.solve(clrs, 50).total(), 240), "CLRS Figure 15.3");
        Random rng = new Random(152);
        for (int t = 0; t < 300; t++) {
            List<FractionalKnapsack.Item> items = new ArrayList<>();
            int n = rng.nextInt(9);
            for (int i = 0; i < n; i++) items.add(new FractionalKnapsack.Item("" + i, 1 + rng.nextInt(9), 1 + rng.nextInt(30)));
            int cap = rng.nextInt(31);
            FractionalKnapsack.Plan p = FractionalKnapsack.solve(items, cap);
            check(Math.abs(p.total() - lpBruteForce(items, cap)) < 1e-6, "optimal vs LP enumeration " + t);
            int partial = 0; double sum = 0;
            for (int i = 0; i < n; i++) { sum += p.amounts()[i]; if (p.amounts()[i] > 0 && p.amounts()[i] < items.get(i).weight()) partial++; }
            check(partial <= 1 && sum <= cap + 1e-9, "at most one partial item " + t);
        }
        List<FractionalKnapsack.Item> barge = FractionalKnapsack.load(Path.of("../data/barge_cargo.csv"));
        FractionalKnapsack.Plan p = FractionalKnapsack.solve(barge, FractionalKnapsack.CAPACITY);
        check(near(p.total(), 219), "barge value");
        check(FractionalKnapsack.byDensity(barge).equals(List.of(5, 1, 4, 3, 0, 2)), "barge density order");
        check(near(p.amounts()[3], 10) && near(p.amounts()[5], 5) && near(p.amounts()[0], 0), "barge amounts");
        System.out.println("All " + passed + " checks passed.");
    }
}
