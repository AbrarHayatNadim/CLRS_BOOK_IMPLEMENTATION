import java.nio.file.Path;
import java.util.Arrays;
import java.util.Comparator;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java ParallelMergeSortTest */
public final class ParallelMergeSortTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    public static void main(String[] args) throws Exception {
        Random rng = new Random(11);
        for (int n = 0; n < 80; n++) {
            Integer[] a = new Integer[n];
            for (int i = 0; i < n; i++) a[i] = rng.nextInt(41) - 20;
            Integer[] b = a.clone(), e = a.clone();
            ParallelMergeSort.sort(b, Comparator.naturalOrder());
            Arrays.sort(e);
            check(Arrays.equals(b, e), "random n=" + n);
        }
        Integer[] same = { 5, 5, 5, 5, 5 };
        ParallelMergeSort.sort(same, Comparator.naturalOrder());
        check(Arrays.equals(same, new Integer[] { 5, 5, 5, 5, 5 }), "duplicates");
        Integer[] s = { 1, 3, 3, 5, 9 };
        for (int x = 0; x <= 10; x++) {
            int expect = 5;
            for (int i = 4; i >= 0; i--) if (x <= s[i]) expect = i;
            check(ParallelMergeSort.findSplitPoint(s, 0, 4, x, Comparator.<Integer>naturalOrder())[0] == expect, "split x=" + x);
        }
        long prev = 0;
        for (int k = 1; k < 12; k++) {
            int n = 1 << k;
            Long[] keys = ParallelMergeSort.lcgKeys(n, k, 1_000_000);
            long[] c = ParallelMergeSort.sort(keys, Comparator.naturalOrder());
            Long[] e = keys.clone();
            Arrays.sort(e);
            double lg = k;
            check(Arrays.equals(keys, e), "lcg sorted n=" + n);
            check(c[0] <= 8 * n * lg + 8 * n && c[0] >= n * lg, "work bound n=" + n);
            check(c[1] <= 4 * lg * lg * lg + 10 && c[1] >= prev && c[1] < c[0], "span bound n=" + n);
            prev = c[1];
        }
        check(Arrays.equals(ParallelMergeSort.lcgKeys(3, 1, 1L << 31), new Long[] { 908834774L, 1093944153L, 1392341196L }), "lcg values");
        ParallelMergeSort.Event[] ev = ParallelMergeSort.load(Path.of("../data/gateway_events.csv")).toArray(new ParallelMergeSort.Event[0]);
        long[] c = ParallelMergeSort.sort(ev, Comparator.comparingInt(ParallelMergeSort.Event::ms));
        int[] ms = Arrays.stream(ev).mapToInt(ParallelMergeSort.Event::ms).toArray();
        check(Arrays.equals(ms, new int[] { 87, 143, 230, 371, 412, 506, 655, 918 }), "gateway order");
        check(c[0] == 138 && c[1] == 40, "gateway work/span");
        Long[] big = ParallelMergeSort.lcgKeys(16384, 2026, 1_000_000);
        c = ParallelMergeSort.sort(big, Comparator.naturalOrder());
        check(c[0] == 1194890 && c[1] == 849, "benchmark n=16384");
        System.out.println("All " + passed + " checks passed.");
    }
}
