import java.nio.file.Path;
import java.util.Arrays;
import java.util.Comparator;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java QuicksortTest */
public final class QuicksortTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    public static void main(String[] args) throws Exception {
        Comparator<Integer> nat = Comparator.naturalOrder();
        Integer[][] edges = { {}, { 1 }, { 2, 1 }, { 1, 1 }, { 3, 2, 1 }, { 1, 2, 3 }, { 4, 4, 4, 4 } };
        for (Integer[] e : edges) {
            Integer[] b = e.clone(), c = e.clone();
            Quicksort.sort(b, nat); Arrays.sort(c);
            check(Arrays.equals(b, c), "edge " + Arrays.toString(e));
        }
        Random rng = new Random(7);
        for (int n = 0; n < 80; n++) {
            Integer[] a = new Integer[n];
            for (int i = 0; i < n; i++) a[i] = rng.nextInt(31) - 15;
            Integer[] b = a.clone(), c = a.clone();
            Quicksort.sort(b, nat); Arrays.sort(c);
            check(Arrays.equals(b, c), "random n=" + n);
        }
        for (int n = 1; n < 40; n++) {
            Integer[] a = new Integer[n];
            for (int i = 0; i < n; i++) a[i] = rng.nextInt(21);
            int x = a[n - 1];
            int q = Quicksort.partition(a, 0, n - 1, nat, new Quicksort.Stats());
            boolean ok = a[q] == x;
            for (int k = 0; k < q; k++) ok &= a[k] <= x;
            for (int k = q + 1; k < n; k++) ok &= a[k] > x;
            check(ok, "partition invariant n=" + n);
        }
        Integer[] sorted = new Integer[50];
        for (int i = 0; i < 50; i++) sorted[i] = i;
        check(Quicksort.sort(sorted, nat).comparisons == 50 * 49 / 2, "sorted input is the worst case");

        Quicksort.Product[] items = Quicksort.load(Path.of("../data/products.csv")).toArray(new Quicksort.Product[0]);
        Quicksort.Stats s = Quicksort.sort(items, Comparator.comparingInt(Quicksort.Product::priceRm));
        check(Arrays.toString(Arrays.stream(items).mapToInt(Quicksort.Product::priceRm).toArray())
                .equals("[19, 35, 49, 65, 79, 89, 129, 159]"), "price order");
        check(items[0].name().equals("USB-C cable"), "cheapest first");
        check(s.comparisons == 14 && s.swaps == 13 && s.partitions == 5, "product counts");
        System.out.println("All " + passed + " checks passed.");
    }
}
