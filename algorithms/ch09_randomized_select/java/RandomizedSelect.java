import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.List;

/**
 * Randomized select (CLRS 4th ed., Section 9.2): the median asking price of condo
 * listings without sorting them. Partition around a random pivot, recurse into one side.
 * Uses the same seeded 64-bit LCG as the Python version, so both make identical choices.
 *
 * Run: javac RandomizedSelect.java && java RandomizedSelect ../data/listings.csv
 */
public final class RandomizedSelect {
    public static final long SEED = 2030;

    public record Listing(String id, String area, int priceK) { }

    public static final class Stats { public long comparisons, partitions; }

    /** state = state * 6364136223846793005 + 1442695040888963407 (mod 2^64). */
    public static final class LCG {
        public long state;
        public LCG(long seed) { state = seed; }
        /** CLRS RANDOM(lo, hi): integer in [lo, hi]. */
        public int randint(int lo, int hi) {
            state = state * 6364136223846793005L + 1442695040888963407L;   // wraps mod 2^64
            return lo + (int) ((state >>> 33) % (hi - lo + 1));
        }
    }

    private RandomizedSelect() { }

    /** CLRS PARTITION (Lomuto) with pivot a[r]. */
    static <T> int partition(List<T> a, int p, int r, Comparator<? super T> cmp, Stats s) {
        T x = a.get(r);
        int i = p - 1;
        for (int j = p; j < r; j++) {
            s.comparisons++;
            if (cmp.compare(a.get(j), x) <= 0) { i++; Collections.swap(a, i, j); }
        }
        Collections.swap(a, i + 1, r);
        return i + 1;
    }

    static <T> int randomizedPartition(List<T> a, int p, int r, Comparator<? super T> cmp, Stats s, LCG rng) {
        int i = rng.randint(p, r);                  // CLRS: i = RANDOM(p, r)
        Collections.swap(a, r, i);
        s.partitions++;
        return partition(a, p, r, cmp, s);
    }

    /** CLRS RANDOMIZED-SELECT: i-th smallest (1-based) of a[p..r]. Rearranges a. */
    public static <T> T randomizedSelect(List<T> a, int p, int r, int i, Comparator<? super T> cmp, Stats s, LCG rng) {
        if (i < 1 || i > r - p + 1) throw new IllegalArgumentException("order statistic i out of range");
        if (p == r) return a.get(p);
        int q = randomizedPartition(a, p, r, cmp, s, rng);
        int k = q - p + 1;
        if (i == k) return a.get(q);
        if (i < k) return randomizedSelect(a, p, q - 1, i, cmp, s, rng);
        return randomizedSelect(a, q + 1, r, i - k, cmp, s, rng);
    }

    /** i-th smallest (1-based) of a copy of a. */
    public static <T> T select(List<T> a, int i, Comparator<? super T> cmp, long seed, Stats s) {
        if (a.isEmpty()) throw new IllegalArgumentException("select from an empty list");
        List<T> b = new ArrayList<>(a);
        return randomizedSelect(b, 0, b.size() - 1, i, cmp, s, new LCG(seed));
    }

    static List<Listing> load(Path csv) throws IOException {
        List<Listing> out = new ArrayList<>();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",");
            out.add(new Listing(f[0], f[1], Integer.parseInt(f[2])));
        }
        return out;
    }

    public static void main(String[] args) throws IOException {
        List<Listing> l = load(Path.of(args.length > 0 ? args[0] : "../data/listings.csv"));
        int n = l.size(), m = (n + 1) / 2;
        Stats s = new Stats();
        Listing med = select(l, m, Comparator.comparingInt(Listing::priceK), SEED, s);
        System.out.printf("Median asking price: RM %dk (%s, %s), %dth of %d listings%n", med.priceK(), med.id(), med.area(), m, n);
        System.out.println("Partitions: " + s.partitions + "  Comparisons: " + s.comparisons);
    }
}
