import java.nio.file.Path;
import java.util.Arrays;
import java.util.Comparator;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java HeapsortTest */
public final class HeapsortTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    public static void main(String[] args) throws Exception {
        Comparator<Integer> nat = Comparator.naturalOrder();
        Integer[][] edges = { {}, { 1 }, { 2, 1 }, { 1, 1 }, { 3, 2, 1 }, { 1, 2, 3 }, { 5, 5, 5, 5 } };
        for (Integer[] e : edges) {
            Integer[] b = e.clone(), c = e.clone();
            Heapsort.sort(b, nat); Arrays.sort(c);
            check(Arrays.equals(b, c), "edge " + Arrays.toString(e));
        }
        Random rng = new Random(6);
        for (int n = 0; n < 80; n++) {
            Integer[] a = new Integer[n];
            for (int i = 0; i < n; i++) a[i] = rng.nextInt(41) - 20;
            Integer[] b = a.clone(), c = a.clone();
            Heapsort.sort(b, nat); Arrays.sort(c);
            check(Arrays.equals(b, c), "random n=" + n);
            Integer[] h = a.clone();
            Heapsort.buildMaxHeap(h, nat, new Heapsort.Stats());
            check(Heapsort.isMaxHeap(h, n, nat), "heap property n=" + n);
        }
        Integer[] root = { 1, 9, 8, 5, 6, 7, 3 };
        Heapsort.maxHeapify(root, root.length, 0, nat, new Heapsort.Stats());
        check(Heapsort.isMaxHeap(root, root.length, nat) && root[0] == 9, "max-heapify fixes root");

        Heapsort.Reading[] r = Heapsort.load(Path.of("../data/fridge_log.csv")).toArray(new Heapsort.Reading[0]);
        Heapsort.Stats s = Heapsort.sort(r, Comparator.comparingDouble(Heapsort.Reading::tempC));
        check(Arrays.toString(Arrays.stream(r).mapToDouble(Heapsort.Reading::tempC).toArray())
                .equals("[2.8, 3.1, 4.0, 4.6, 5.2, 6.4, 7.9, 8.3]"), "fridge log order");
        check(r[7].time().equals("08:00"), "excursion is the 08:00 reading");
        check(s.comparisons == 28 && s.swaps == 21, "fridge log counts");
        System.out.println("All " + passed + " checks passed.");
    }
}
