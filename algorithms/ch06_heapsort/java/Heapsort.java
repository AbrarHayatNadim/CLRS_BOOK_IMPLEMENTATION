import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Locale;

/**
 * Heapsort (CLRS 4th ed., Chapter 6, Sections 6.2-6.4): a vaccine cold-chain data
 * logger sorts its last 8 fridge temperatures in place, then reports min, median,
 * max and excursions outside 2-8 °C. 0-based: LEFT(i) = 2i+1, RIGHT(i) = 2i+2.
 *
 * Run: javac Heapsort.java && java Heapsort ../data/fridge_log.csv
 */
public final class Heapsort {
    public record Reading(String time, double tempC) { }

    public static final class Stats { public long comparisons, swaps; }

    private Heapsort() { }

    static int left(int i) { return 2 * i + 1; }    // CLRS: LEFT(i) = 2i
    static int right(int i) { return 2 * i + 2; }   // CLRS: RIGHT(i) = 2i + 1
    static int parent(int i) { return (i - 1) / 2; }

    private static <T> void swap(T[] a, int i, int j) { T t = a[i]; a[i] = a[j]; a[j] = t; }

    /** CLRS MAX-HEAPIFY(A, i): let a[i] sink until its subtree is a max-heap. */
    public static <T> void maxHeapify(T[] a, int heapSize, int i, Comparator<? super T> cmp, Stats s) {
        int l = left(i), r = right(i), largest = i;
        if (l < heapSize) { s.comparisons++; if (cmp.compare(a[l], a[largest]) > 0) largest = l; }
        if (r < heapSize) { s.comparisons++; if (cmp.compare(a[r], a[largest]) > 0) largest = r; }
        if (largest != i) {
            swap(a, i, largest);                     // exchange A[i] with A[largest]
            s.swaps++;
            maxHeapify(a, heapSize, largest, cmp, s);
        }
    }

    /** CLRS BUILD-MAX-HEAP(A, n): heapify internal nodes bottom-up. */
    public static <T> void buildMaxHeap(T[] a, Comparator<? super T> cmp, Stats s) {
        for (int i = a.length / 2 - 1; i >= 0; i--) maxHeapify(a, a.length, i, cmp, s);   // CLRS: floor(n/2) downto 1
    }

    /** CLRS HEAPSORT(A, n): ascending by cmp, in place. */
    public static <T> Stats sort(T[] a, Comparator<? super T> cmp) {
        Stats s = new Stats();
        buildMaxHeap(a, cmp, s);
        for (int i = a.length - 1; i > 0; i--) {     // CLRS: for i = n downto 2
            swap(a, 0, i);                           // current maximum goes to its final slot
            s.swaps++;
            maxHeapify(a, i, 0, cmp, s);             // heap size is now i
        }
        return s;
    }

    static <T> boolean isMaxHeap(T[] a, int heapSize, Comparator<? super T> cmp) {
        for (int c = 1; c < heapSize; c++) if (cmp.compare(a[parent(c)], a[c]) < 0) return false;
        return true;
    }

    static List<Reading> load(Path csv) throws IOException {
        List<Reading> out = new ArrayList<>();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",");
            out.add(new Reading(f[0], Double.parseDouble(f[1])));
        }
        return out;
    }

    public static void main(String[] args) throws IOException {
        Reading[] r = load(Path.of(args.length > 0 ? args[0] : "../data/fridge_log.csv")).toArray(new Reading[0]);
        Stats s = sort(r, Comparator.comparingDouble(Reading::tempC));
        int n = r.length;
        double median = n % 2 == 1 ? r[n / 2].tempC() : (r[n / 2 - 1].tempC() + r[n / 2].tempC()) / 2;
        List<String> sorted = new ArrayList<>(), exc = new ArrayList<>();
        for (Reading x : r) {
            sorted.add(String.format(Locale.ROOT, "%.1f", x.tempC()));
            if (x.tempC() < 2.0 || x.tempC() > 8.0) exc.add(String.format(Locale.ROOT, "%s %.1f", x.time(), x.tempC()));
        }
        System.out.println("Sorted (deg C): " + String.join(", ", sorted));
        System.out.println(String.format(Locale.ROOT, "Min %.1f  Median %.1f  Max %.1f", r[0].tempC(), median, r[n - 1].tempC()));
        System.out.println("Excursions outside 2-8 deg C: " + (exc.isEmpty() ? "none" : String.join(", ", exc)));
        System.out.println("Comparisons: " + s.comparisons + "  Swaps: " + s.swaps);
    }
}
