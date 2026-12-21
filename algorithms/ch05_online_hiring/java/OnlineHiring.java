import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

/**
 * The online hiring (secretary) problem (CLRS 4th ed., Section 5.4.4, ONLINE-MAXIMUM): a landlord
 * accepts a tenant's rent offer when offers arrive one a day and refusals are final. Observe the
 * first k = n/e offers, then take the first one that beats them all. Same seeded LCG as Python.
 *
 * Run: javac OnlineHiring.java && java OnlineHiring ../data/offers.csv
 */
public final class OnlineHiring {
    public static final long SEED = 2026;

    public record Offer(String tenant, int rent) { }

    public static final class LCG {
        public long state;
        public LCG(long seed) { state = seed; }
        /** CLRS RANDOM(lo, hi): integer in [lo, hi]. */
        public int randint(int lo, int hi) {
            state = state * 6364136223846793005L + 1442695040888963407L;   // wraps mod 2^64
            return lo + (int) ((state >>> 33) % (hi - lo + 1));
        }
    }

    private OnlineHiring() { }

    /** CLRS RANDOMLY-PERMUTE (0-based). */
    public static void randomlyPermute(int[] a, LCG rng) {
        for (int i = 0; i < a.length; i++) {
            int j = rng.randint(i, a.length - 1);
            int t = a[i]; a[i] = a[j]; a[j] = t;
        }
    }

    /** CLRS ONLINE-MAXIMUM(k, n): 0-based index of the accepted candidate. */
    public static int onlineMaximum(int k, int[] scores) {
        int n = scores.length;
        if (n == 0) throw new IllegalArgumentException("no candidates");
        if (k < 0 || k >= n) throw new IllegalArgumentException("need 0 <= k < n");
        long best = Long.MIN_VALUE;                   // CLRS: bestscore = -infinity
        for (int i = 0; i < k; i++) if (scores[i] > best) best = scores[i];   // observe only
        for (int i = k; i < n; i++) if (scores[i] > best) return i;            // first better one
        return n - 1;                                 // forced to take the last
    }

    public static int bestK(int n) { return (int) (n / Math.E); }

    /** Exact success probability for a uniformly random order. */
    public static double successProbability(int k, int n) {
        if (k == 0) return 1.0 / n;
        double s = 0;
        for (int i = k + 1; i <= n; i++) s += 1.0 / (i - 1);
        return (double) k / n * s;
    }

    public static String fixed4(long num, long den) {
        long x = (num * 10000 * 2 + den) / (2 * den);
        return (x / 10000) + "." + String.format("%04d", x % 10000);
    }

    /** wins[k] over `trials` random orders of ranks 0..n-1, for every k. */
    public static long[] simulate(int n, int trials, LCG rng) {
        long[] wins = new long[n];
        int[] a = new int[n];
        for (int t = 0; t < trials; t++) {
            for (int i = 0; i < n; i++) a[i] = i;
            randomlyPermute(a, rng);
            for (int k = 0; k < n; k++) if (a[onlineMaximum(k, a)] == n - 1) wins[k]++;
        }
        return wins;
    }

    static List<Offer> load(Path csv) throws IOException {
        List<Offer> out = new ArrayList<>();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",");
            out.add(new Offer(f[1], Integer.parseInt(f[2].trim())));
        }
        return out;
    }

    public static void main(String[] args) throws IOException {
        List<Offer> offers = load(Path.of(args.length > 0 ? args[0] : "../data/offers.csv"));
        int n = offers.size();
        int[] rents = offers.stream().mapToInt(Offer::rent).toArray();
        int k = bestK(n), bench = Integer.MIN_VALUE, mx = Integer.MIN_VALUE;
        for (int i = 0; i < k; i++) bench = Math.max(bench, rents[i]);
        for (int r : rents) mx = Math.max(mx, r);
        int i = onlineMaximum(k, rents);
        System.out.println("n = " + n + " offers, observe k = " + k + " (n/e = " + String.format("%.2f", n / Math.E)
                + "), benchmark RM " + bench);
        System.out.println("Accepted day " + (i + 1) + ": " + offers.get(i).tenant() + " at RM " + rents[i]
                + "; best offer was RM " + mx + ": " + (rents[i] == mx ? "best chosen" : "missed the best"));
        LCG rng = new LCG(SEED);
        int trials = 10000;
        long[] wins = simulate(n, trials, rng);
        System.out.println("Success rate over " + trials + " random orders (simulated / exact):");
        for (int kk = 0; kk < n; kk++)
            System.out.println("  k = " + kk + ": " + fixed4(wins[kk], trials) + " / "
                    + String.format("%.4f", successProbability(kk, n)) + (kk == k ? "  <- k = n/e" : ""));
        long[] w100 = simulate(100, 5000, rng);
        int k100 = bestK(100);
        System.out.println("n = 100, k = " + k100 + ": " + fixed4(w100[k100], 5000) + " simulated / "
                + String.format("%.4f", successProbability(k100, 100)) + " exact (1/e = " + String.format("%.4f", 1 / Math.E) + ")");
    }
}
