import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java MinMaxTest */
public final class MinMaxTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    static int bound(int n) { return n % 2 == 1 ? 3 * (n - 1) / 2 : 3 * n / 2 - 2; }

    public static void main(String[] args) throws Exception {
        Comparator<Integer> nat = Comparator.naturalOrder();
        try { MinMax.minMax(new ArrayList<Integer>(), nat, new MinMax.Stats()); check(false, "empty throws"); }
        catch (IllegalArgumentException e) { check(true, "empty throws"); }
        int[] r = MinMax.minMax(List.of(7), nat, new MinMax.Stats());
        check(r[0] == 0 && r[1] == 0, "one item");
        r = MinMax.minMax(List.of(5, 2), nat, new MinMax.Stats());
        check(r[0] == 1 && r[1] == 0, "two items");
        Random rng = new Random(9);
        for (int n = 1; n < 80; n++) {
            List<Integer> a = new ArrayList<>();
            for (int i = 0; i < n; i++) a.add(rng.nextInt(41) - 20);
            MinMax.Stats s = new MinMax.Stats();
            r = MinMax.minMax(a, nat, s);
            check(a.get(r[0]).equals(Collections.min(a)) && a.get(r[1]).equals(Collections.max(a)), "random values n=" + n);
            check(s.comparisons == bound(n), "comparison count n=" + n);
        }
        List<MinMax.Tick> t = MinMax.load(Path.of("../data/ticks.csv"));
        MinMax.Stats s = new MinMax.Stats();
        r = MinMax.minMax(t, Comparator.comparingDouble(MinMax.Tick::price), s);
        check(t.get(r[0]).time().equals("12:00") && t.get(r[0]).price() == 9.36, "ticks low");
        check(t.get(r[1]).time().equals("15:00") && t.get(r[1]).price() == 9.55, "ticks high");
        check(s.comparisons == 13 && MinMax.naiveComparisons(t.size()) == 18, "ticks counts");
        System.out.println("All " + passed + " checks passed.");
    }
}
