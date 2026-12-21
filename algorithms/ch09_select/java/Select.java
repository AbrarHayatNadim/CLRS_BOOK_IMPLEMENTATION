import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.List;

/**
 * Deterministic linear-time selection (CLRS 4th ed., Section 9.3, SELECT with groups of 5
 * and the median of medians): the p95 response time of a payment API with a worst-case
 * O(n) guarantee.
 *
 * Run: javac Select.java && java Select ../data/latency.csv
 */
public final class Select {
    public record Request(String id, int ms) { }

    public static final class Stats { public long comparisons, calls; }

    private Select() { }

    private static <T> boolean gt(T a, T b, Comparator<? super T> cmp, Stats s) {
        s.comparisons++;
        return cmp.compare(a, b) > 0;
    }

    /** CLRS PARTITION-AROUND: partition a[p..r] around the element x (found by identity). */
    static <T> int partitionAround(List<T> a, int p, int r, T x, Comparator<? super T> cmp, Stats s) {
        int at = -1;
        for (int j = p; j <= r; j++) if (a.get(j) == x) { at = j; break; }
        if (at < 0) throw new IllegalStateException("pivot not in range");
        Collections.swap(a, at, r);
        int i = p - 1;
        for (int j = p; j < r; j++) {
            s.comparisons++;
            if (cmp.compare(a.get(j), x) <= 0) { i++; Collections.swap(a, i, j); }
        }
        Collections.swap(a, i + 1, r);
        return i + 1;
    }

    /** CLRS SELECT: i-th smallest (1-based) of a[p..r], worst-case linear. Rearranges a. */
    public static <T> T select(List<T> a, int p, int r, int i, Comparator<? super T> cmp, Stats s) {
        if (i < 1 || i > r - p + 1) throw new IllegalArgumentException("order statistic i out of range");
        s.calls++;
        while ((r - p + 1) % 5 != 0) {                     // step 1: peel off minimums
            for (int j = p + 1; j <= r; j++) if (gt(a.get(p), a.get(j), cmp, s)) Collections.swap(a, p, j);
            if (i == 1) return a.get(p);
            p++; i--;
        }
        int g = (r - p + 1) / 5;
        for (int j = p; j < p + g; j++) {                  // step 2: sort each strided group of 5
            for (int t = 1; t < 5; t++) {
                int b = t;
                while (b > 0 && gt(a.get(j + (b - 1) * g), a.get(j + b * g), cmp, s)) {
                    Collections.swap(a, j + (b - 1) * g, j + b * g);
                    b--;
                }
            }
        }
        T x = select(a, p + 2 * g, p + 3 * g - 1, (g + 1) / 2, cmp, s);   // step 3: median of medians
        int q = partitionAround(a, p, r, x, cmp, s);       // step 4
        int k = q - p + 1;
        if (i == k) return a.get(q);
        if (i < k) return select(a, p, q - 1, i, cmp, s);
        return select(a, q + 1, r, i - k, cmp, s);
    }

    public static <T> T orderStatistic(List<T> a, int i, Comparator<? super T> cmp, Stats s) {
        if (a.isEmpty()) throw new IllegalArgumentException("select from an empty list");
        List<T> b = new ArrayList<>(a);
        return select(b, 0, b.size() - 1, i, cmp, s);
    }

    /** Nearest-rank percentile: ceil(pct / 100 * n). */
    public static int nearestRank(int n, int pct) { return Math.max(1, (pct * n + 99) / 100); }

    static List<Request> load(Path csv) throws IOException {
        List<Request> out = new ArrayList<>();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",");
            out.add(new Request(f[0], Integer.parseInt(f[1])));
        }
        return out;
    }

    public static void main(String[] args) throws IOException {
        List<Request> reqs = load(Path.of(args.length > 0 ? args[0] : "../data/latency.csv"));
        int n = reqs.size(), rank = nearestRank(n, 95);
        Stats s = new Stats();
        Request x = orderStatistic(reqs, rank, Comparator.comparingInt(Request::ms), s);
        System.out.printf("p95 latency: %d ms (%s), rank %d of %d requests%n", x.ms(), x.id(), rank, n);
        System.out.println("Comparisons: " + s.comparisons + "  SELECT calls: " + s.calls);
    }
}
