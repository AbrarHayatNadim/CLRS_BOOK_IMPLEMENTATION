import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

/**
 * Insertion sort (CLRS 4th ed., Section 2.1): keep a trader's watch list ranked
 * by today's price change, best first. Stable; counts comparisons and shifts.
 *
 * Run: javac InsertionSort.java && java InsertionSort ../data/watchlist.csv
 */
public final class InsertionSort {
    public record Quote(String ticker, double changePct) { }

    public static final class Stats { public long comparisons, shifts; }

    private InsertionSort() { }

    /** CLRS INSERTION-SORT, generic over any comparator. */
    public static <T> Stats sort(T[] a, Comparator<? super T> cmp) {
        Stats s = new Stats();
        for (int i = 1; i < a.length; i++) {          // CLRS: for i = 2 to n
            T key = a[i];
            int j = i - 1;
            while (j >= 0) {
                s.comparisons++;
                if (cmp.compare(key, a[j]) >= 0) break; // a[j] not after key: stop (stable)
                a[j + 1] = a[j];                         // shift right
                s.shifts++;
                j--;
            }
            a[j + 1] = key;                              // insert
        }
        return s;
    }

    static List<Quote> load(Path csv) throws IOException {
        List<Quote> out = new ArrayList<>();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",");
            out.add(new Quote(f[0], Double.parseDouble(f[1])));
        }
        return out;
    }

    public static void main(String[] args) throws IOException {
        Quote[] q = load(Path.of(args.length > 0 ? args[0] : "../data/watchlist.csv")).toArray(new Quote[0]);
        Stats s = sort(q, Comparator.comparingDouble(Quote::changePct).reversed());
        StringBuilder sb = new StringBuilder();
        for (Quote x : q) sb.append(String.format("%s %+.1f%%, ", x.ticker(), x.changePct()));
        System.out.println("Ranked: " + sb.substring(0, sb.length() - 2));
        System.out.println("Comparisons: " + s.comparisons + "  Shifts: " + s.shifts);
    }
}
