import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

/**
 * Random permutation by swapping (CLRS 4th ed., Section 5.3, RANDOMLY-PERMUTE, Fisher-Yates):
 * an unpredictable visiting order for surprise branch audits, plus a chi-square uniformity test
 * against the biased "swap with RANDOM(1, n)" variant. Same seeded 64-bit LCG as the Python version.
 *
 * Run: javac RandomPermutation.java && java RandomPermutation ../data/branches.csv
 */
public final class RandomPermutation {
    public static final long SEED = 2025;
    public static final long CHI2_CRIT_X100 = 3517;   // chi-square, 23 df, 5% level = 35.17

    /** CLRS RANDOM(lo, hi). */
    public interface Rand { int randint(int lo, int hi); }

    public static final class LCG implements Rand {
        public long state;
        public LCG(long seed) { state = seed; }
        @Override public int randint(int lo, int hi) {
            state = state * 6364136223846793005L + 1442695040888963407L;   // wraps mod 2^64
            return lo + (int) ((state >>> 33) % (hi - lo + 1));
        }
    }

    public record Branch(String code, String name) { }

    private RandomPermutation() { }

    /** CLRS RANDOMLY-PERMUTE (0-based): swap a[i] with a[RANDOM(i, n - 1)]. */
    public static <T> void randomlyPermute(List<T> a, Rand rng) {
        int n = a.size();
        for (int i = 0; i < n; i++) {                 // CLRS: for i = 1 to n
            int j = rng.randint(i, n - 1);            // CLRS: RANDOM(i, n)
            T t = a.get(i); a.set(i, a.get(j)); a.set(j, t);
        }
    }

    /** The biased variant: swap a[i] with a[RANDOM(0, n - 1)]. */
    public static <T> void naivePermute(List<T> a, Rand rng) {
        int n = a.size();
        for (int i = 0; i < n; i++) {
            int j = rng.randint(0, n - 1);
            T t = a.get(i); a.set(i, a.get(j)); a.set(j, t);
        }
    }

    /** Lexicographic rank of a permutation of 0..n-1 (0 .. n!-1). */
    static int rank(List<Integer> p) {
        int n = p.size(), r = 0;
        for (int i = 0; i < n; i++) {
            int smaller = 0;
            for (int j = i + 1; j < n; j++) if (p.get(j) < p.get(i)) smaller++;
            r = r * (n - i) + smaller;
        }
        return r;
    }

    /** counts[rank] for `trials` shuffles of 0..n-1; naive selects the biased variant. */
    public static long[] countOrders(boolean naive, int n, int trials, Rand rng) {
        int f = 1;
        for (int i = 2; i <= n; i++) f *= i;
        long[] counts = new long[f];
        for (int t = 0; t < trials; t++) {
            List<Integer> a = new ArrayList<>();
            for (int i = 0; i < n; i++) a.add(i);
            if (naive) naivePermute(a, rng); else randomlyPermute(a, rng);
            counts[rank(a)]++;
        }
        return counts;
    }

    /** Pearson chi-square times 100, rounded half up, in exact integer arithmetic. */
    public static long chiSquareX100(long[] counts, long trials) {
        long k = counts.length, num = 0;
        for (long o : counts) num += (k * o - trials) * (k * o - trials);
        long den = k * trials;
        return (num * 100 * 2 + den) / (2 * den);
    }

    public static String fmt2(long x100) { return (x100 / 100) + "." + String.format("%02d", x100 % 100); }

    static List<Branch> load(Path csv) throws IOException {
        List<Branch> out = new ArrayList<>();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",");
            out.add(new Branch(f[0], f[1]));
        }
        return out;
    }

    public static void main(String[] args) throws IOException {
        List<Branch> order = load(Path.of(args.length > 0 ? args[0] : "../data/branches.csv"));
        LCG rng = new LCG(SEED);
        randomlyPermute(order, rng);
        List<String> codes = new ArrayList<>();
        for (Branch b : order) codes.add(b.code());
        System.out.println("Audit order: " + String.join(" -> ", codes));
        int trials = 120000;
        long[] fy = countOrders(false, 4, trials, rng);
        long[] nv = countOrders(true, 4, trials, rng);
        System.out.println("Uniformity test: " + trials + " shuffles of 4 items, 24 orders, expected " + (trials / 24) + " each");
        String[] names = { "RANDOMLY-PERMUTE", "Naive swap with RANDOM(1, n)" };
        long[][] all = { fy, nv };
        for (int k = 0; k < 2; k++) {
            long mn = Long.MAX_VALUE, mx = 0;
            for (long c : all[k]) { mn = Math.min(mn, c); mx = Math.max(mx, c); }
            long x = chiSquareX100(all[k], trials);
            String verdict = x < CHI2_CRIT_X100 ? "consistent with uniform" : "NOT uniform";
            System.out.println("  " + names[k] + ": min " + mn + " max " + mx + " chi-square " + fmt2(x)
                    + " (5% critical value " + fmt2(CHI2_CRIT_X100) + "): " + verdict);
        }
    }
}
