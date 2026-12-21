import java.nio.file.Path;
import java.util.Arrays;
import java.util.Comparator;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java MergeSortTest */
public final class MergeSortTest {
    private static int passed = 0;

    private static void check(boolean ok, String name) {
        if (!ok) throw new AssertionError("FAILED: " + name);
        passed++;
    }

    private static long bruteInversions(Integer[] a) {
        long c = 0;
        for (int i = 0; i < a.length; i++) for (int j = i + 1; j < a.length; j++) if (a[i] > a[j]) c++;
        return c;
    }

    public static void main(String[] args) throws Exception {
        // edge cases
        Integer[][] cases = { {}, {1}, {2, 1}, {1, 1, 1}, {3, 2, 1}, {0, 1, 2, 3, 4} };
        for (Integer[] c : cases) {
            Integer[] b = c.clone(), e = c.clone();
            MergeSort.sort(b, Comparator.naturalOrder());
            Arrays.sort(e);
            check(Arrays.equals(b, e), "edge " + Arrays.toString(c));
        }
        // random arrays vs Arrays.sort and brute-force inversions
        Random rng = new Random(42);
        for (int n = 0; n < 200; n += 7) {
            Integer[] a = new Integer[n];
            for (int i = 0; i < n; i++) a[i] = rng.nextInt(101) - 50;
            Integer[] b = a.clone(), e = a.clone();
            MergeSort.Stats s = MergeSort.sort(b, Comparator.naturalOrder());
            Arrays.sort(e);
            check(Arrays.equals(b, e), "random n=" + n);
            check(s.inversions == bruteInversions(a), "inversions n=" + n);
        }
        // stability on ties
        String[] items = { "1a", "0b", "1c", "0d" };
        MergeSort.sort(items, Comparator.comparing(x -> x.charAt(0)));
        check(Arrays.equals(items, new String[] { "0b", "0d", "1a", "1c" }), "stable");
        // the bank feed
        MergeSort.Transaction[] feed = MergeSort.load(Path.of("../data/transactions.csv")).toArray(new MergeSort.Transaction[0]);
        MergeSort.Stats s = MergeSort.sort(feed, Comparator.comparing(MergeSort.Transaction::time));
        String order = String.join(",", Arrays.stream(feed).map(MergeSort.Transaction::id).toList());
        check(order.equals("T7,T4,T2,T6,T1,T8,T3,T5"), "bank feed order");
        check(s.inversions == 15 && s.comparisons == 17, "bank feed counts");
        System.out.println("All " + passed + " checks passed.");
    }
}
