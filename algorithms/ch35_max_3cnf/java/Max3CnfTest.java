import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

/** Dependency-free tests. Run: javac *.java && java Max3CnfTest */
public final class Max3CnfTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    static List<Max3Cnf.Lit[]> random3Cnf(Max3Cnf.Lcg rng, int n, int m) {
        List<Max3Cnf.Lit[]> cl = new ArrayList<>();
        for (int i = 0; i < m; i++) {
            List<Integer> vs = new ArrayList<>();
            while (vs.size() < 3) { int v = rng.randint(0, n - 1); if (!vs.contains(v)) vs.add(v); }
            Max3Cnf.Lit[] c = new Max3Cnf.Lit[3];
            for (int k = 0; k < 3; k++) c[k] = new Max3Cnf.Lit(vs.get(k), rng.randint(0, 1) == 1);
            cl.add(c);
        }
        return cl;
    }

    public static void main(String[] args) throws Exception {
        Max3Cnf.Lcg r = new Max3Cnf.Lcg(1);
        check(r.next() == 908834774L && r.next() == 1093944153L && r.next() == 1392341196L, "LCG matches Python");
        Max3Cnf.Lcg rng = new Max3Cnf.Lcg(7);
        for (int t = 0; t < 40; t++) {
            int n = rng.randint(3, 7), m = rng.randint(1, 12);
            List<Max3Cnf.Lit[]> cl = random3Cnf(rng, n, m);
            long total = 0;
            for (int mask = 0; mask < (1 << n); mask++) {
                boolean[] x = new boolean[n];
                for (int v = 0; v < n; v++) x[v] = (mask >> v & 1) == 1;
                total += Max3Cnf.count(Max3Cnf.satisfied(cl, x));
            }
            check(total * 8 == 7L * m * (1L << n), "exact expectation 7m/8 t=" + t);
            int best = Max3Cnf.count(Max3Cnf.satisfied(cl, Max3Cnf.optimum(n, cl)));
            check(8 * best >= 7 * m, "optimum >= 7m/8 t=" + t);
            check(best / Max3Cnf.expectedSatisfied(cl) <= 8.0 / 7 + 1e-12, "ratio <= 8/7 t=" + t);
        }
        Max3Cnf.Lcg mc = new Max3Cnf.Lcg(2024);
        List<Max3Cnf.Lit[]> big = random3Cnf(mc, 8, 40);
        int[] hist = Max3Cnf.repeatedRuns(8, big, mc, 4000);
        long s = 0;
        for (int i = 0; i < hist.length; i++) s += (long) i * hist[i];
        check(Math.abs(s / (4000.0 * 40) - 7.0 / 8) < 0.01, "Monte Carlo near 7/8");
        Max3Cnf.Instance in = Max3Cnf.load(Path.of("../data/roster_clauses.csv"));
        Max3Cnf.Lcg run = new Max3Cnf.Lcg(Max3Cnf.SEED);
        boolean[] x = Max3Cnf.randomAssignment(6, run);
        check(Arrays.equals(x, new boolean[] { false, true, false, true, false, false }), "roster assignment");
        check(Max3Cnf.count(Max3Cnf.satisfied(in.clauses(), x)) == 9, "9 of 10 satisfied");
        int[] h = Max3Cnf.repeatedRuns(6, in.clauses(), run, 1000);
        check(h[7] == 11 && h[8] == 417 && h[9] == 394 && h[10] == 178, "histogram");
        check(Arrays.equals(Max3Cnf.optimum(6, in.clauses()), new boolean[] { false, false, true, false, true, false }), "optimum");
        System.out.println("All " + passed + " checks passed.");
    }
}
