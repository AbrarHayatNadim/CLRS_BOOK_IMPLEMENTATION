import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

/**
 * Simultaneous minimum and maximum (CLRS 4th ed., Section 9.1): a stock's intraday
 * low and high from price ticks, with at most 3*floor(n/2) comparisons.
 *
 * Run: javac MinMax.java && java MinMax ../data/ticks.csv
 */
public final class MinMax {
    public record Tick(String time, double price) { }

    public static final class Stats { public long comparisons; }

    private MinMax() { }

    /** Returns {index of a minimum, index of a maximum}. Processes items in pairs. */
    public static <T> int[] minMax(List<T> a, Comparator<? super T> cmp, Stats s) {
        int n = a.size();
        if (n == 0) throw new IllegalArgumentException("minMax of an empty list");
        int lo, hi, start;
        if (n % 2 == 1) {                       // odd n: first item is both min and max so far
            lo = hi = 0; start = 1;
        } else {                                // even n: one comparison sets up min and max
            s.comparisons++;
            if (cmp.compare(a.get(1), a.get(0)) < 0) { lo = 1; hi = 0; } else { lo = 0; hi = 1; }
            start = 2;
        }
        for (int i = start; i + 1 < n; i += 2) {
            int small, large;
            s.comparisons++;                    // 1: compare the pair with each other
            if (cmp.compare(a.get(i + 1), a.get(i)) < 0) { small = i + 1; large = i; } else { small = i; large = i + 1; }
            s.comparisons++;                    // 2: smaller one vs current minimum
            if (cmp.compare(a.get(small), a.get(lo)) < 0) lo = small;
            s.comparisons++;                    // 3: larger one vs current maximum
            if (cmp.compare(a.get(hi), a.get(large)) < 0) hi = large;
        }
        return new int[] { lo, hi };
    }

    public static int naiveComparisons(int n) { return n > 0 ? 2 * (n - 1) : 0; }

    static List<Tick> load(Path csv) throws IOException {
        List<Tick> out = new ArrayList<>();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",");
            out.add(new Tick(f[0], Double.parseDouble(f[1])));
        }
        return out;
    }

    public static void main(String[] args) throws IOException {
        List<Tick> t = load(Path.of(args.length > 0 ? args[0] : "../data/ticks.csv"));
        Stats s = new Stats();
        int[] r = minMax(t, Comparator.comparingDouble(Tick::price), s);
        System.out.printf("Low: RM %.2f at %s  High: RM %.2f at %s%n",
                t.get(r[0]).price(), t.get(r[0]).time(), t.get(r[1]).price(), t.get(r[1]).time());
        System.out.println("Comparisons: " + s.comparisons + " (separate scans: " + naiveComparisons(t.size()) + ")");
    }
}
