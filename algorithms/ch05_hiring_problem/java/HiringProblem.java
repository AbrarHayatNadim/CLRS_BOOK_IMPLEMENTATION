import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

/**
 * The hiring problem (CLRS 4th ed., Sections 5.1-5.3): HIRE-ASSISTANT and
 * RANDOMIZED-HIRE-ASSISTANT for a fintech hiring contract developers from an agency.
 * Uses the same seeded 64-bit LCG as the Python version, so both print identical numbers.
 *
 * Run: javac HiringProblem.java && java HiringProblem ../data/candidates.csv
 */
public final class HiringProblem {
    public static final long SEED = 2021;
    public static final int INTERVIEW_COST = 200, HIRE_COST = 3000;

    public record Candidate(String name, int score) { }

    /** Positions (0-based) of hired candidates, and the number of interviews. */
    public record Result(List<Integer> hired, int interviews) {
        public int hires() { return hired.size(); }
        public long cost() { return (long) interviews * INTERVIEW_COST + (long) hires() * HIRE_COST; }
    }

    public static final class LCG {
        public long state;
        public LCG(long seed) { state = seed; }
        /** CLRS RANDOM(lo, hi): integer in [lo, hi]. */
        public int randint(int lo, int hi) {
            state = state * 6364136223846793005L + 1442695040888963407L;   // wraps mod 2^64
            return lo + (int) ((state >>> 33) % (hi - lo + 1));
        }
    }

    private HiringProblem() { }

    /** CLRS RANDOMLY-PERMUTE: swap a[i] with a[RANDOM(i, n - 1)]. */
    public static void randomlyPermute(int[] a, LCG rng) {
        for (int i = 0; i < a.length; i++) {
            int j = rng.randint(i, a.length - 1);
            int t = a[i]; a[i] = a[j]; a[j] = t;
        }
    }

    /** CLRS HIRE-ASSISTANT: hire every candidate better than the current one. */
    public static Result hireAssistant(int[] scores) {
        int best = -1;                                   // CLRS: dummy candidate 0
        List<Integer> hired = new ArrayList<>();
        for (int i = 0; i < scores.length; i++) {        // interview candidate i
            if (best < 0 || scores[i] > scores[best]) { best = i; hired.add(i); }
        }
        return new Result(hired, scores.length);
    }

    /** CLRS RANDOMIZED-HIRE-ASSISTANT. order receives the permutation of original indices. */
    public static Result randomizedHireAssistant(int[] scores, LCG rng, int[] order) {
        for (int i = 0; i < order.length; i++) order[i] = i;
        randomlyPermute(order, rng);
        int[] s = new int[scores.length];
        for (int i = 0; i < s.length; i++) s[i] = scores[order[i]];
        return hireAssistant(s);
    }

    public static double harmonic(int n) {
        double h = 0;
        for (int k = 1; k <= n; k++) h += 1.0 / k;
        return h;
    }

    /** num/den rounded half-up to 4 decimals with integer arithmetic (identical to Python). */
    public static String fixed4(long num, long den) {
        long x = (num * 10000 * 2 + den) / (2 * den);
        return (x / 10000) + "." + String.format("%04d", x % 10000);
    }

    /** Returns {total hires, hist[1], ..., hist[n]} over `trials` random orders of n ranks. */
    public static long[] simulate(int n, int trials, LCG rng) {
        long[] out = new long[n + 1];
        int[] ranks = new int[n], order = new int[n];
        for (int i = 0; i < n; i++) ranks[i] = i;
        for (int t = 0; t < trials; t++) {
            int h = randomizedHireAssistant(ranks, rng, order).hires();
            out[0] += h;
            out[h]++;
        }
        return out;
    }

    static List<Candidate> load(Path csv) throws IOException {
        List<Candidate> out = new ArrayList<>();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",");
            out.add(new Candidate(f[0], Integer.parseInt(f[1].trim())));
        }
        return out;
    }

    static String names(List<Candidate> c, List<Integer> idx) {
        List<String> s = new ArrayList<>();
        for (int i : idx) s.add(c.get(i).name());
        return String.join(", ", s);
    }

    public static void main(String[] args) throws IOException {
        List<Candidate> c = load(Path.of(args.length > 0 ? args[0] : "../data/candidates.csv"));
        int n = c.size();
        int[] scores = new int[n];
        for (int i = 0; i < n; i++) scores[i] = c.get(i).score();
        Result r = hireAssistant(scores);
        System.out.println("Agency order: hired " + names(c, r.hired()));
        System.out.println("  hires " + r.hires() + " of " + n + ", cost RM " + r.cost());
        LCG rng = new LCG(SEED);
        int[] order = new int[n];
        Result rr = randomizedHireAssistant(scores, rng, order);
        List<Integer> ord = new ArrayList<>(), hiredOrig = new ArrayList<>();
        for (int k : order) ord.add(k);
        for (int i : rr.hired()) hiredOrig.add(order[i]);
        System.out.println("Shuffled order: " + names(c, ord));
        System.out.println("  hired " + names(c, hiredOrig) + "; hires " + rr.hires() + ", cost RM " + rr.cost());
        long[] sim = simulate(n, 10000, rng);
        System.out.println("n = " + n + ": average hires over 10000 shuffles " + fixed4(sim[0], 10000)
                + " vs H_" + n + " = " + String.format("%.4f", harmonic(n)));
        StringBuilder sb = new StringBuilder("  hires histogram:");
        for (int k = 1; k <= n; k++) sb.append(" ").append(k).append(":").append(sim[k]);
        System.out.println(sb);
        long[] sim100 = simulate(100, 5000, rng);
        System.out.println("n = 100: average hires over 5000 shuffles " + fixed4(sim100[0], 5000)
                + " vs H_100 = " + String.format("%.4f", harmonic(100)));
        System.out.println("Expected cost for n = " + n + ": RM " + String.format("%.0f", n * INTERVIEW_COST + HIRE_COST * harmonic(n))
                + " (worst case RM " + (n * (INTERVIEW_COST + HIRE_COST)) + ")");
    }
}
