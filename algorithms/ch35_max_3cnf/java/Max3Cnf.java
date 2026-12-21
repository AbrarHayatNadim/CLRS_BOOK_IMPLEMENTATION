import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/**
 * Randomized MAX-3-CNF satisfiability (CLRS 4th ed., Section 35.4): draft a Saturday roster for
 * 6 nurses satisfying as many of 10 three-way rules as possible. Each variable is set true with
 * probability 1/2; a clause fails with probability 1/8, so E[satisfied] = 7m/8 and the algorithm
 * is a randomized 8/7-approximation (Theorem 35.6). The seeded 64-bit LCG is identical to the
 * Python version, so both print the same numbers. The optimum is found over all 2^n assignments.
 *
 * Run: javac Max3Cnf.java && java Max3Cnf ../data/roster_clauses.csv
 */
public final class Max3Cnf {
    public static final long SEED = 35;
    public static final int TRIALS = 1000;

    /** A literal: variable index and whether it is negated. */
    public record Lit(int v, boolean neg) { }

    public record Instance(List<String> variables, List<Lit[]> clauses, List<String> ids) { }

    public static final class Lcg {
        private long state;
        public Lcg(long seed) { state = seed; }
        public long next() { state = state * 6364136223846793005L + 1442695040888963407L; return state >>> 33; }
        /** CLRS RANDOM(lo, hi), inclusive. */
        public int randint(int lo, int hi) { return lo + (int) (next() % (hi - lo + 1)); }
    }

    private Max3Cnf() { }

    public static boolean[] satisfied(List<Lit[]> clauses, boolean[] x) {
        boolean[] out = new boolean[clauses.size()];
        for (int i = 0; i < clauses.size(); i++)
            for (Lit l : clauses.get(i)) if (x[l.v()] != l.neg()) { out[i] = true; break; }
        return out;
    }

    public static int count(boolean[] b) {
        int k = 0;
        for (boolean t : b) if (t) k++;
        return k;
    }

    /** Each variable is 1 with probability 1/2, independently. */
    public static boolean[] randomAssignment(int n, Lcg rng) {
        boolean[] x = new boolean[n];
        for (int v = 0; v < n; v++) x[v] = rng.randint(0, 1) == 1;
        return x;
    }

    public static double expectedSatisfied(List<Lit[]> clauses) {
        double e = 0;
        for (Lit[] c : clauses) {
            Set<Integer> vs = new HashSet<>();
            for (Lit l : c) vs.add(l.v());
            e += 1 - Math.pow(0.5, vs.size());
        }
        return e;
    }

    /** Exact MAX-SAT over all 2^n assignments, same order as Python's product((False, True), repeat=n). */
    public static boolean[] optimum(int n, List<Lit[]> clauses) {
        boolean[] best = new boolean[n];
        int bestK = -1;
        for (int mask = 0; mask < (1 << n); mask++) {
            boolean[] x = new boolean[n];
            for (int v = 0; v < n; v++) x[v] = (mask >> (n - 1 - v) & 1) == 1;   // first variable = most significant
            int k = count(satisfied(clauses, x));
            if (k > bestK) { bestK = k; best = x; }
        }
        return best;
    }

    public static int[] repeatedRuns(int n, List<Lit[]> clauses, Lcg rng, int trials) {
        int[] hist = new int[clauses.size() + 1];
        for (int t = 0; t < trials; t++) hist[count(satisfied(clauses, randomAssignment(n, rng)))]++;
        return hist;
    }

    static Instance load(Path csv) throws IOException {
        List<String> lines = Files.readAllLines(csv);
        List<String> vars = new ArrayList<>(), ids = new ArrayList<>();
        List<Lit[]> clauses = new ArrayList<>();
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",");
            Lit[] c = new Lit[3];
            for (int k = 0; k < 3; k++) {
                String s = f[1 + k];
                boolean neg = s.startsWith("!");
                String name = neg ? s.substring(1) : s;
                if (!vars.contains(name)) vars.add(name);
                c[k] = new Lit(vars.indexOf(name), neg);
            }
            clauses.add(c);
            ids.add(f[0]);
        }
        return new Instance(vars, clauses, ids);
    }

    static String show(List<String> vars, boolean[] x) {
        List<String> out = new ArrayList<>();
        for (int v = 0; v < x.length; v++) out.add(vars.get(v) + "=" + (x[v] ? "T" : "F"));
        return String.join(" ", out);
    }

    public static void main(String[] args) throws IOException {
        Instance in = load(Path.of(args.length > 0 ? args[0] : "../data/roster_clauses.csv"));
        int n = in.variables().size(), m = in.clauses().size();
        Lcg rng = new Lcg(SEED);
        boolean[] x = randomAssignment(n, rng);
        boolean[] sat = satisfied(in.clauses(), x);
        int k = count(sat);
        List<String> failed = new ArrayList<>();
        for (int i = 0; i < m; i++) if (!sat[i]) failed.add(in.ids().get(i));
        System.out.println("Random roster: " + show(in.variables(), x));
        System.out.println("Satisfied: " + k + "/" + m + "  Failed: " + (failed.isEmpty() ? "none" : String.join(", ", failed)));
        int[] hist = repeatedRuns(n, in.clauses(), rng, TRIALS);
        long total = 0;
        List<String> h = new ArrayList<>();
        for (int i = 0; i < hist.length; i++) { total += (long) i * hist[i]; if (hist[i] > 0) h.add(i + ":" + hist[i]); }
        double e = expectedSatisfied(in.clauses());
        System.out.printf("%d more runs: average %.3f satisfied (expected 7m/8 = %.3f)%n", TRIALS, (double) total / TRIALS, e);
        System.out.println("Histogram: " + String.join(" ", h));
        boolean[] ox = optimum(n, in.clauses());
        int ok = count(satisfied(in.clauses(), ox));
        System.out.println("Optimum: " + show(in.variables(), ox) + " satisfies " + ok + "/" + m);
        System.out.printf("Ratio this run: %d/%d = %.3f%n", ok, k, (double) ok / k);
        System.out.printf("Ratio optimum/expected: %d/%.3f = %.3f (guarantee <= 8/7 = 1.143)%n", ok, e, ok / e);
    }
}
