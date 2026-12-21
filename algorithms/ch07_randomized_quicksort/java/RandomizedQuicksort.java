import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

/**
 * Randomized quicksort (CLRS 4th ed., Section 7.3): re-sort a payment settlement log
 * by timestamp before reconciliation. The log usually arrives almost in order, the
 * worst case for plain last-element quicksort. RANDOM(p, r) comes from a seeded 64-bit
 * LCG identical to the Python version, so both print the same counts.
 *
 * Run: javac RandomizedQuicksort.java && java RandomizedQuicksort ../data/settlement_log.csv
 */
public final class RandomizedQuicksort {
    public record Record(String time, String channel, double amountRm) {
        int minutes() { String[] f = time.split(":"); return Integer.parseInt(f[0]) * 60 + Integer.parseInt(f[1]); }
    }

    public static final class Stats { public long comparisons, swaps, partitions; }

    /** state = state * 6364136223846793005 + 1442695040888963407 (mod 2^64); output the top 31 bits. */
    public static final class Lcg {
        private long state;
        public Lcg(long seed) { state = seed; }
        public long next() { state = state * 6364136223846793005L + 1442695040888963407L; return state >>> 33; }
        /** CLRS RANDOM(lo, hi), inclusive. */
        public int randint(int lo, int hi) { return lo + (int) (next() % (hi - lo + 1)); }
    }

    public static final long SEED = 2;

    private RandomizedQuicksort() { }

    private static <T> void swap(T[] a, int i, int j) { T t = a[i]; a[i] = a[j]; a[j] = t; }

    /** CLRS PARTITION(A, p, r), pivot a[r]. */
    static <T> int partition(T[] a, int p, int r, Comparator<? super T> cmp, Stats s) {
        T x = a[r];
        int i = p - 1;
        s.partitions++;
        for (int j = p; j < r; j++) {
            s.comparisons++;
            if (cmp.compare(a[j], x) <= 0) { i++; swap(a, i, j); s.swaps++; }
        }
        swap(a, i + 1, r);
        s.swaps++;
        return i + 1;
    }

    /** CLRS RANDOMIZED-PARTITION(A, p, r). */
    static <T> int randomizedPartition(T[] a, int p, int r, Comparator<? super T> cmp, Stats s, Lcg rng) {
        int i = rng.randint(p, r);       // i = RANDOM(p, r)
        swap(a, r, i);                   // exchange A[r] with A[i]
        s.swaps++;
        return partition(a, p, r, cmp, s);
    }

    /** CLRS RANDOMIZED-QUICKSORT(A, p, r); rng == null gives plain QUICKSORT for comparison. */
    static <T> void quicksort(T[] a, int p, int r, Comparator<? super T> cmp, Stats s, Lcg rng) {
        if (p < r) {
            int q = rng == null ? partition(a, p, r, cmp, s) : randomizedPartition(a, p, r, cmp, s, rng);
            quicksort(a, p, q - 1, cmp, s, rng);
            quicksort(a, q + 1, r, cmp, s, rng);
        }
    }

    public static <T> Stats sort(T[] a, Comparator<? super T> cmp, Lcg rng) {
        Stats s = new Stats();
        quicksort(a, 0, a.length - 1, cmp, s, rng);
        return s;
    }

    static List<Record> load(Path csv) throws IOException {
        List<Record> out = new ArrayList<>();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",");
            out.add(new Record(f[0], f[1], Double.parseDouble(f[2])));
        }
        return out;
    }

    static Integer[] range(int n) { Integer[] a = new Integer[n]; for (int i = 0; i < n; i++) a[i] = i; return a; }

    public static void main(String[] args) throws IOException {
        Record[] log = load(Path.of(args.length > 0 ? args[0] : "../data/settlement_log.csv")).toArray(new Record[0]);
        Comparator<Record> byTime = Comparator.comparingInt(Record::minutes);
        Stats plain = sort(log.clone(), byTime, null);
        Stats rs = sort(log, byTime, new Lcg(SEED));
        List<String> out = new ArrayList<>();
        for (Record x : log) out.add(x.time() + " " + x.channel());
        System.out.println("In time order: " + String.join(", ", out));
        System.out.println("Log of 8: randomized " + rs.comparisons + " comparisons vs plain " + plain.comparisons);
        Stats plainBig = sort(range(1000), Comparator.naturalOrder(), null);
        Stats randBig = sort(range(1000), Comparator.naturalOrder(), new Lcg(SEED));
        System.out.println("Sorted log of 1000: randomized " + randBig.comparisons + " comparisons vs plain " + plainBig.comparisons);
    }
}
