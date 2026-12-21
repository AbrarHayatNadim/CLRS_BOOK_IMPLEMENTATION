import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java RandomizedSelectTest */
public final class RandomizedSelectTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    private static boolean throwsIAE(Runnable r) {
        try { r.run(); return false; } catch (IllegalArgumentException e) { return true; }
    }

    public static void main(String[] args) throws Exception {
        RandomizedSelect.LCG g = new RandomizedSelect.LCG(7);
        int[] want = { 8, 1, 3, 3, 5, 9, 4, 4 };
        boolean same = true;
        for (int w : want) same &= g.randint(0, 9) == w;
        check(same, "LCG sequence matches Python");
        check(Long.toUnsignedString(g.state).equals("5940934178883179151"), "LCG state matches Python");

        Comparator<Integer> nat = Comparator.naturalOrder();
        check(RandomizedSelect.select(List.of(42), 1, nat, 1, new RandomizedSelect.Stats()) == 42, "one item");
        check(RandomizedSelect.select(List.of(5, 5, 5, 5), 3, nat, 1, new RandomizedSelect.Stats()) == 5, "duplicates");
        check(throwsIAE(() -> RandomizedSelect.select(new ArrayList<Integer>(), 1, nat, 1, new RandomizedSelect.Stats())), "empty");
        check(throwsIAE(() -> RandomizedSelect.select(List.of(1, 2, 3), 4, nat, 1, new RandomizedSelect.Stats())), "i too big");
        check(throwsIAE(() -> RandomizedSelect.select(List.of(1, 2, 3), 0, nat, 1, new RandomizedSelect.Stats())), "i zero");

        Random rng = new Random(17);
        for (int n = 1; n < 40; n++) {
            List<Integer> a = new ArrayList<>();
            for (int k = 0; k < n; k++) a.add(rng.nextInt(16));
            List<Integer> ref = new ArrayList<>(a); Collections.sort(ref);
            boolean ok = true;
            for (int i = 1; i <= n; i++) ok &= RandomizedSelect.select(a, i, nat, 2030, new RandomizedSelect.Stats()).equals(ref.get(i - 1));
            check(ok, "every rank n=" + n);
        }

        List<RandomizedSelect.Listing> l = RandomizedSelect.load(Path.of("../data/listings.csv"));
        RandomizedSelect.Stats s = new RandomizedSelect.Stats();
        RandomizedSelect.Listing m = RandomizedSelect.select(l, 5, Comparator.comparingInt(RandomizedSelect.Listing::priceK), RandomizedSelect.SEED, s);
        check(m.id().equals("L8") && m.priceK() == 590, "listings median");
        check(s.partitions == 3 && s.comparisons == 14, "listings counts");
        System.out.println("All " + passed + " checks passed.");
    }
}
