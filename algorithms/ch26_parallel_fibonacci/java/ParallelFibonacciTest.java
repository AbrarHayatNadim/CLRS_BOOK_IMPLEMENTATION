import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ForkJoinPool;

/** Dependency-free tests. Run: javac *.java && java ParallelFibonacciTest */
public final class ParallelFibonacciTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    public static void main(String[] args) throws Exception {
        long[] v = new long[1];
        for (int n = 0; n < 16; n++) {
            ParallelFibonacci.Dag d = ParallelFibonacci.build(n, v);
            check(v[0] == ParallelFibonacci.fib(n), "value n=" + n);
            check(ParallelFibonacci.work(d) == ParallelFibonacci.workFormula(n), "work n=" + n);
            check(ParallelFibonacci.span(d) == ParallelFibonacci.spanFormula(n), "span n=" + n);
        }
        for (int n = 0; n < 13; n++) {
            ParallelFibonacci.Dag d = ParallelFibonacci.build(n, v);
            int t1 = ParallelFibonacci.work(d), tinf = ParallelFibonacci.span(d);
            for (int P : new int[] { 1, 2, 3, 4, 7, 100 }) {
                List<List<Integer>> steps = ParallelFibonacci.greedySchedule(d, P);
                Map<Integer, Integer> when = new HashMap<>();
                boolean sizes = true;
                for (int t = 0; t < steps.size(); t++) { sizes &= steps.get(t).size() <= P; for (int x : steps.get(t)) when.put(x, t); }
                boolean order = true;
                for (ParallelFibonacci.Edge e : d.edges) order &= when.get(e.u()) < when.get(e.v());
                int[] b = ParallelFibonacci.bounds(t1, tinf, P);
                check(sizes && when.size() == t1 && order, "valid schedule n=" + n + " P=" + P);
                check(b[0] <= steps.size() && steps.size() <= b[1], "greedy bound n=" + n + " P=" + P);
            }
            check(ParallelFibonacci.greedySchedule(d, t1).size() == tinf, "infinite processors reach span n=" + n);
        }
        check(ForkJoinPool.commonPool().invoke(new ParallelFibonacci.PFib(25)) == 75025, "ForkJoinPool P-FIB(25)");
        ParallelFibonacci.Dag d4 = ParallelFibonacci.build(4, v);
        check(ParallelFibonacci.work(d4) == 17 && ParallelFibonacci.span(d4) == 8, "demo work/span");
        check(ParallelFibonacci.greedySchedule(d4, 2).size() == 11, "demo T_2");
        ParallelFibonacci.Dag d20 = ParallelFibonacci.build(20, v);
        check(v[0] == 6765 && ParallelFibonacci.work(d20) == 43781 && ParallelFibonacci.span(d20) == 40, "benchmark work/span");
        check(ParallelFibonacci.greedySchedule(d20, 16).size() == 2751, "benchmark T_16");
        check(ParallelFibonacci.greedySchedule(d20, 1024).size() == 72, "benchmark T_1024");
        System.out.println("All " + passed + " checks passed.");
    }
}
