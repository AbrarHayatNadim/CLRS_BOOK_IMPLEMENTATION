import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

/**
 * Quicksort with the Lomuto partition (CLRS 4th ed., Sections 7.1-7.2): an online
 * shop's "sort by price: low to high" button. The pivot is the last element.
 *
 * Run: javac Quicksort.java && java Quicksort ../data/products.csv
 */
public final class Quicksort {
    public record Product(String name, int priceRm) { }

    public static final class Stats { public long comparisons, swaps, partitions; }

    private Quicksort() { }

    private static <T> void swap(T[] a, int i, int j) { T t = a[i]; a[i] = a[j]; a[j] = t; }

    /** CLRS PARTITION(A, p, r): pivot x = a[r]; returns its final index. */
    public static <T> int partition(T[] a, int p, int r, Comparator<? super T> cmp, Stats s) {
        T x = a[r];
        int i = p - 1;                                   // highest index in the low side
        s.partitions++;
        for (int j = p; j < r; j++) {                    // CLRS: for j = p to r - 1
            s.comparisons++;
            if (cmp.compare(a[j], x) <= 0) {
                i++;
                swap(a, i, j);                           // exchange A[i] with A[j]
                s.swaps++;
            }
        }
        swap(a, i + 1, r);                               // pivot into place
        s.swaps++;
        return i + 1;
    }

    /** CLRS QUICKSORT(A, p, r). */
    public static <T> void quicksort(T[] a, int p, int r, Comparator<? super T> cmp, Stats s) {
        if (p < r) {
            int q = partition(a, p, r, cmp, s);
            quicksort(a, p, q - 1, cmp, s);
            quicksort(a, q + 1, r, cmp, s);
        }
    }

    public static <T> Stats sort(T[] a, Comparator<? super T> cmp) {
        Stats s = new Stats();
        quicksort(a, 0, a.length - 1, cmp, s);
        return s;
    }

    static List<Product> load(Path csv) throws IOException {
        List<Product> out = new ArrayList<>();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",");
            out.add(new Product(f[0], Integer.parseInt(f[1])));
        }
        return out;
    }

    public static void main(String[] args) throws IOException {
        Product[] items = load(Path.of(args.length > 0 ? args[0] : "../data/products.csv")).toArray(new Product[0]);
        Stats s = sort(items, Comparator.comparingInt(Product::priceRm));
        List<String> out = new ArrayList<>();
        for (Product x : items) out.add(x.name() + " RM" + x.priceRm());
        System.out.println("Low to high: " + String.join(", ", out));
        System.out.println("Comparisons: " + s.comparisons + "  Swaps: " + s.swaps + "  Partitions: " + s.partitions);
    }
}
