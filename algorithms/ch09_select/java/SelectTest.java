import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java SelectTest */
public final class SelectTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    private static boolean throwsIAE(Runnable r) {
        try { r.run(); return false; } catch (IllegalArgumentException e) { return true; }
    }

    public static void main(String[] args) throws Exception {
        Comparator<Integer> nat = Comparator.naturalOrder();
        check(Select.orderStatistic(List.of(7), 1, nat, new Select.Stats()) == 7, "one item");
        check(Select.orderStatistic(List.of(5, 5, 5, 5, 5, 5, 5), 4, nat, new Select.Stats()) == 5, "duplicates");
        check(throwsIAE(() -> Select.orderStatistic(new ArrayList<Integer>(), 1, nat, new Select.Stats())), "empty");
        check(throwsIAE(() -> Select.orderStatistic(List.of(1, 2, 3), 0, nat, new Select.Stats())), "i zero");
        check(throwsIAE(() -> Select.orderStatistic(List.of(1, 2, 3), 4, nat, new Select.Stats())), "i too big");

        Random rng = new Random(5);
        for (int n = 1; n < 60; n++) {
            List<Integer> a = new ArrayList<>();
            for (int k = 0; k < n; k++) a.add(rng.nextInt(n / 2 + 2));
            List<Integer> ref = new ArrayList<>(a); Collections.sort(ref);
            boolean ok = true;
            for (int i = 1; i <= n; i++) ok &= Select.orderStatistic(a, i, nat, new Select.Stats()).equals(ref.get(i - 1));
            check(ok, "every rank n=" + n);
        }
        for (int n : new int[] { 100, 1000, 5000 }) {
            List<Integer> asc = new ArrayList<>(), desc = new ArrayList<>();
            for (int k = 0; k < n; k++) { asc.add(k); desc.add(n - k); }
            for (List<Integer> a : List.of(asc, desc)) {
                Select.Stats s = new Select.Stats();
                Select.orderStatistic(a, n / 2, nat, s);
                check(s.comparisons < 25L * n, "linear comparisons n=" + n);
            }
        }
        check(Select.nearestRank(20, 95) == 19 && Select.nearestRank(100, 99) == 99, "nearest rank");

        List<Select.Request> reqs = Select.load(Path.of("../data/latency.csv"));
        Select.Stats s = new Select.Stats();
        Select.Request x = Select.orderStatistic(reqs, Select.nearestRank(reqs.size(), 95), Comparator.comparingInt(Select.Request::ms), s);
        check(x.id().equals("R14") && x.ms() == 410, "latency p95");
        check(s.comparisons == 106 && s.calls == 7, "latency counts");
        System.out.println("All " + passed + " checks passed.");
    }
}
