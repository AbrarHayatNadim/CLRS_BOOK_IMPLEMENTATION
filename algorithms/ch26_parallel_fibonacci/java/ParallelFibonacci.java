import java.io.IOException;
import java.math.BigDecimal;
import java.math.RoundingMode;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.PriorityQueue;
import java.util.concurrent.ForkJoinPool;
import java.util.concurrent.RecursiveTask;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * P-FIB, fork-join parallel Fibonacci (CLRS 4th ed., Section 26.1): record the computation DAG,
 * compute work, span and parallelism exactly, and simulate a greedy scheduler on P processors
 * (lowest strand id first) to compare T_P with the bound T1/P + Tinf. Strands: A "spawn", B "call",
 * C "sync" per instance with n >= 2, one "leaf" strand per base case; each costs one unit.
 * The value is also computed truly in parallel with ForkJoinPool (fork = spawn, join = sync).
 *
 * Run: javac ParallelFibonacci.java && java ParallelFibonacci ../data/job.json
 */
public final class ParallelFibonacci {
    public record Strand(int id, int n, String kind, int depth) { }
    public record Edge(int u, int v, String kind) { }

    public static final class Dag {
        public final List<Strand> strands = new ArrayList<>();
        public final List<Edge> edges = new ArrayList<>();
        int add(int n, String kind, int depth) { strands.add(new Strand(strands.size(), n, kind, depth)); return strands.size() - 1; }
    }

    private ParallelFibonacci() { }

    /** Serial run of P-FIB(n) that records the DAG. Returns {F(n), first strand, last strand}. */
    public static long[] pFib(int n, Dag dag, int depth) {
        if (n <= 1) {                                          // CLRS: if n <= 1 return n
            int s = dag.add(n, "leaf", depth);
            return new long[] { n, s, s };
        }
        int a = dag.add(n, "spawn", depth);                    // CLRS: x = spawn P-FIB(n - 1)
        long[] x = pFib(n - 1, dag, depth + 1);
        dag.edges.add(new Edge(a, (int) x[1], "spawn"));
        int b = dag.add(n, "call", depth);                     // CLRS: y = P-FIB(n - 2)
        dag.edges.add(new Edge(a, b, "cont"));
        long[] y = pFib(n - 2, dag, depth + 1);
        dag.edges.add(new Edge(b, (int) y[1], "call"));
        int c = dag.add(n, "sync", depth);                     // CLRS: sync; return x + y
        dag.edges.add(new Edge((int) x[2], c, "return"));
        dag.edges.add(new Edge((int) y[2], c, "return"));
        return new long[] { x[0] + y[0], a, c };
    }

    public static Dag build(int n, long[] value) {
        Dag d = new Dag();
        value[0] = pFib(n, d, 0)[0];
        return d;
    }

    public static int work(Dag d) { return d.strands.size(); }

    /** Longest path in strands; edges always go from lower to higher id, so id order is topological. */
    public static List<Integer> spanPath(Dag d) {
        int m = d.strands.size();
        int[] best = new int[m], back = new int[m];
        List<List<Integer>> preds = new ArrayList<>();
        for (int i = 0; i < m; i++) { preds.add(new ArrayList<>()); best[i] = 1; back[i] = -1; }
        for (Edge e : d.edges) preds.get(e.v()).add(e.u());
        for (int v = 0; v < m; v++)
            for (int u : preds.get(v))
                if (best[u] + 1 > best[v]) { best[v] = best[u] + 1; back[v] = u; }
        int v = -1;
        for (int i = 0; i < m; i++) if (v == -1 || best[i] > best[v]) v = i;
        List<Integer> path = new ArrayList<>();
        for (; v != -1; v = back[v]) path.add(v);
        Collections.reverse(path);
        return path;
    }

    public static int span(Dag d) { return spanPath(d).size(); }

    public static long fib(int n) { long a = 0, b = 1; for (int i = 0; i < n; i++) { long t = a + b; a = b; b = t; } return a; }
    public static long workFormula(int n) { return 4 * fib(n + 1) - 3; }
    public static long spanFormula(int n) { return n <= 1 ? 1 : 2L * n; }

    /** Greedy scheduler: each step runs up to P ready strands, lowest id first. Returns the steps. */
    public static List<List<Integer>> greedySchedule(Dag d, int P) {
        if (P < 1) throw new IllegalArgumentException("need at least one processor");
        int m = d.strands.size();
        int[] indeg = new int[m];
        List<List<Integer>> succ = new ArrayList<>();
        for (int i = 0; i < m; i++) succ.add(new ArrayList<>());
        for (Edge e : d.edges) { succ.get(e.u()).add(e.v()); indeg[e.v()]++; }
        PriorityQueue<Integer> ready = new PriorityQueue<>();
        for (int v = 0; v < m; v++) if (indeg[v] == 0) ready.add(v);
        List<List<Integer>> steps = new ArrayList<>();
        while (!ready.isEmpty()) {
            List<Integer> run = new ArrayList<>();
            int take = Math.min(P, ready.size());
            for (int k = 0; k < take; k++) run.add(ready.poll());
            steps.add(run);
            for (int u : run)
                for (int v : succ.get(u))
                    if (--indeg[v] == 0) ready.add(v);
        }
        return steps;
    }

    /** {max(ceil(T1/P), Tinf), floor(T1/P) + Tinf}. */
    public static int[] bounds(int t1, int tinf, int P) { return new int[] { Math.max((t1 + P - 1) / P, tinf), t1 / P + tinf }; }

    /** Real fork-join version: fork() plays spawn, join() plays sync. */
    static final class PFib extends RecursiveTask<Long> {
        final int n;
        PFib(int n) { this.n = n; }
        @Override protected Long compute() {
            if (n <= 1) return (long) n;
            PFib x = new PFib(n - 1);
            x.fork();                                          // spawn
            long y = new PFib(n - 2).compute();                // call
            return x.join() + y;                               // sync
        }
    }

    /** Python-identical formatting: round the exact binary value, ties to even. */
    static String fmt(double x, int d) { return new BigDecimal(x).setScale(d, RoundingMode.HALF_EVEN).toPlainString(); }

    static int intField(String json, String key) {
        Matcher m = Pattern.compile("\"" + key + "\"\\s*:\\s*(\\d+)").matcher(json);
        if (!m.find()) throw new IllegalArgumentException("missing " + key);
        return Integer.parseInt(m.group(1));
    }

    static int[] intArray(String json, String key) {
        Matcher m = Pattern.compile("\"" + key + "\"\\s*:\\s*\\[([^\\]]*)\\]").matcher(json);
        if (!m.find()) throw new IllegalArgumentException("missing " + key);
        String[] f = m.group(1).split(",");
        int[] out = new int[f.length];
        for (int i = 0; i < f.length; i++) out[i] = Integer.parseInt(f[i].trim());
        return out;
    }

    public static void main(String[] args) throws IOException {
        String cfg = Files.readString(Path.of(args.length > 0 ? args[0] : "../data/job.json"));
        int n = intField(cfg, "demo_n"), P = intField(cfg, "demo_processors");
        long[] v = new long[1];
        Dag dag = build(n, v);
        int t1 = work(dag), tinf = span(dag), tp = greedySchedule(dag, P).size();
        int[] b = bounds(t1, tinf, P);
        System.out.println("P-FIB(" + n + ") = " + v[0] + ": work T1 = " + t1 + ", span Tinf = " + tinf
                + ", parallelism = " + fmt((double) t1 / tinf, 3));
        System.out.println("Greedy on P = " + P + ": T_P = " + tp + " steps; lower bound max(ceil(T1/P), Tinf) = " + b[0]
                + ", upper bound floor(T1/P + Tinf) = " + b[1]);
        n = intField(cfg, "bench_n");
        dag = build(n, v);
        t1 = work(dag); tinf = span(dag);
        System.out.println("Benchmark P-FIB(" + n + ") = " + v[0] + ": work T1 = " + t1 + ", span Tinf = " + tinf
                + ", parallelism = " + fmt((double) t1 / tinf, 1));
        for (int p : intArray(cfg, "processors")) {
            int t = greedySchedule(dag, p).size();
            b = bounds(t1, tinf, p);
            System.out.println(String.format("P = %4d: T_P = %5d  bounds [%5d, %5d]  speedup = %7s", p, t, b[0], b[1],
                    fmt((double) t1 / t, 2)));
        }
        long real = ForkJoinPool.commonPool().invoke(new PFib(n));
        if (real != v[0]) throw new IllegalStateException("ForkJoinPool result differs");
    }
}
