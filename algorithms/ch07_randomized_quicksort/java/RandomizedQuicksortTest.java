import java.nio.file.Path;
import java.util.Arrays;
import java.util.Comparator;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java RandomizedQuicksortTest */
public final class RandomizedQuicksortTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    public static void main(String[] args) throws Exception {
        RandomizedQuicksort.Lcg g = new RandomizedQuicksort.Lcg(2);
        check(g.next() == 1649717740L && g.next() == 1969491882L && g.next() == 1484760456L, "LCG matches Python");

        Comparator<Integer> nat = Comparator.naturalOrder();
        Integer[][] edges = { {}, { 1 }, { 2, 1 }, { 1, 1 }, { 3, 2, 1 }, { 1, 2, 3 }, { 4, 4, 4, 4 } };
        for (Integer[] e : edges) {
            Integer[] b = e.clone(), c = e.clone();
            RandomizedQuicksort.sort(b, nat, new RandomizedQuicksort.Lcg(RandomizedQuicksort.SEED)); Arrays.sort(c);
            check(Arrays.equals(b, c), "edge " + Arrays.toString(e));
        }
        Random rng = new Random(12);
        for (int n = 0; n < 80; n++) {
            Integer[] a = new Integer[n];
            for (int i = 0; i < n; i++) a[i] = rng.nextInt(31) - 15;
            Integer[] b = a.clone(), c = a.clone();
            RandomizedQuicksort.sort(b, nat, new RandomizedQuicksort.Lcg(n)); Arrays.sort(c);
            check(Arrays.equals(b, c), "random n=" + n);
        }
        int n = 1000;
        check(RandomizedQuicksort.sort(RandomizedQuicksort.range(n), nat, null).comparisons == (long) n * (n - 1) / 2,
                "plain quicksort on sorted input is quadratic");
        double h = 0; for (int k = 1; k <= n; k++) h += 1.0 / k;
        double expected = 2 * (n + 1) * h - 4 * n, total = 0;
        for (int s = 0; s < 30; s++) total += RandomizedQuicksort.sort(RandomizedQuicksort.range(n), nat, new RandomizedQuicksort.Lcg(s)).comparisons;
        check(Math.abs(total / 30 - expected) / expected < 0.10, "mean comparisons near 2(n+1)H_n - 4n");

        RandomizedQuicksort.Record[] log = RandomizedQuicksort.load(Path.of("../data/settlement_log.csv")).toArray(new RandomizedQuicksort.Record[0]);
        Comparator<RandomizedQuicksort.Record> byTime = Comparator.comparingInt(RandomizedQuicksort.Record::minutes);
        RandomizedQuicksort.Stats plain = RandomizedQuicksort.sort(log.clone(), byTime, null);
        RandomizedQuicksort.Stats rs = RandomizedQuicksort.sort(log, byTime, new RandomizedQuicksort.Lcg(RandomizedQuicksort.SEED));
        check(String.join(",", Arrays.stream(log).map(RandomizedQuicksort.Record::time).toList())
                .equals("09:02,09:05,09:09,09:11,09:14,09:20,09:23,09:31"), "time order");
        check(rs.comparisons == 16 && plain.comparisons == 26, "log comparisons");
        check(RandomizedQuicksort.sort(RandomizedQuicksort.range(1000), nat, new RandomizedQuicksort.Lcg(RandomizedQuicksort.SEED)).comparisons == 10178,
                "1000-record comparisons match Python");
        System.out.println("All " + passed + " checks passed.");
    }
}
