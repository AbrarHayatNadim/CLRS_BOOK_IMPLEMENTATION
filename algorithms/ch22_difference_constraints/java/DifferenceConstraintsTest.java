import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java DifferenceConstraintsTest */
public final class DifferenceConstraintsTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    static boolean satisfies(long[] x, List<DifferenceConstraints.Constraint> cons) {
        for (DifferenceConstraints.Constraint c : cons) if (x[c.j()] - x[c.i()] > c.b()) return false;
        return true;
    }

    static DifferenceConstraints.Constraint c(int j, int i, long b) { return new DifferenceConstraints.Constraint(j, i, b); }

    /** Brute force over the box [-5n, 0]^n: is the system feasible, and the best sum of a solution. */
    static long[] brute(int n, List<DifferenceConstraints.Constraint> cons) {
        long[] x = new long[n + 1];
        long[] best = { 0, Long.MIN_VALUE };            // {found, max sum}
        search(1, n, x, cons, best);
        return best;
    }

    static void search(int k, int n, long[] x, List<DifferenceConstraints.Constraint> cons, long[] best) {
        if (k > n) {
            if (satisfies(x, cons)) {
                best[0] = 1;
                best[1] = Math.max(best[1], Arrays.stream(x).sum());
            }
            return;
        }
        for (long v = -5L * n; v <= 0; v++) { x[k] = v; search(k + 1, n, x, cons, best); }
    }

    public static void main(String[] args) throws Exception {
        DifferenceConstraints.Solution s = DifferenceConstraints.solve(1, List.of());
        check(s.feasible() && s.x()[1] == 0, "one free variable");
        List<DifferenceConstraints.Constraint> book = List.of(c(1, 2, 0), c(1, 5, -1), c(2, 5, 1), c(3, 1, 5),
                c(4, 1, 4), c(4, 3, -1), c(5, 3, -3), c(5, 4, -3));
        s = DifferenceConstraints.solve(5, book);
        check(s.feasible() && Arrays.equals(s.x(), new long[] { 0, -5, -3, 0, -1, -4 }), "8-constraint example");
        s = DifferenceConstraints.solve(3, List.of(c(2, 1, 3), c(3, 2, -2), c(1, 3, -2)));
        check(!s.feasible() && s.cycle().size() == 3, "infeasible cycle");
        Random rng = new Random(22);
        for (int t = 0; t < 250; t++) {
            int n = 1 + rng.nextInt(3), m = rng.nextInt(7);
            List<DifferenceConstraints.Constraint> cons = new ArrayList<>();
            for (int k = 0; k < m && n > 1; k++) {
                int j = 1 + rng.nextInt(n), i;
                do { i = 1 + rng.nextInt(n); } while (i == j);
                cons.add(c(j, i, rng.nextInt(11) - 5));
            }
            s = DifferenceConstraints.solve(n, cons);
            long[] b = brute(n, cons);
            check(s.feasible() == (b[0] == 1), "random feasibility " + t);
            if (s.feasible()) {
                check(satisfies(s.x(), cons), "random solution valid " + t);
                check(Arrays.stream(s.x()).sum() == b[1], "random solution maximal " + t);
            }
        }
        DifferenceConstraints.Batch bt = DifferenceConstraints.load(Path.of("../data/batch_constraints.csv"));
        check(bt.jobs.equals(List.of("v0", "L", "I", "R", "G", "B")), "jobs");
        s = DifferenceConstraints.solve(5, bt.cons);
        check(s.feasible() && Arrays.equals(s.x(), new long[] { 0, -90, -60, -40, 0, -50 }), "batch solution");
        List<DifferenceConstraints.Constraint> tighter = new ArrayList<>(bt.cons);
        tighter.add(c(4, 1, 80));
        check(!DifferenceConstraints.solve(5, tighter).feasible(), "tighter deadline infeasible");
        System.out.println("All " + passed + " checks passed.");
    }
}
