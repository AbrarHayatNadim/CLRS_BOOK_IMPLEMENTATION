import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;

/**
 * Systems of difference constraints solved with Bellman-Ford (CLRS 4th ed., Section 22.4): time a
 * bank's overnight batch jobs under "at least / at most k minutes apart" rules. Each rule
 * x_j - x_i <= b becomes an edge (v_i, v_j) of weight b; an extra source v_0 has 0-weight edges to all
 * variables. No negative cycle: x_i = delta(v_0, v_i) is a solution; a negative cycle: infeasible.
 *
 * Shared conventions with the Python version: variables numbered 1..n by first appearance in the file;
 * edges are (v_0, v_i) in variable order, then one per constraint in file order. INF = Long.MAX_VALUE,
 * pi = -1 is NIL.
 *
 * Run: javac DifferenceConstraints.java && java DifferenceConstraints ../data/batch_constraints.csv
 */
public final class DifferenceConstraints {
    public static final long INF = Long.MAX_VALUE;

    /** Directed edge u -> v with weight w. */
    public record Edge(int u, int v, long w) { }

    /** Constraint x_j - x_i <= b (variables numbered from 1). */
    public record Constraint(int j, int i, long b) { }

    /** feasible, x (x[0] unused) when feasible, else a negative cycle. */
    public record Solution(boolean feasible, long[] x, List<Integer> cycle) { }

    private DifferenceConstraints() { }

    /** CLRS: RELAX(u, v, w). */
    static boolean relax(Edge e, long[] d, int[] pi) {
        if (d[e.u()] != INF && d[e.u()] + e.w() < d[e.v()]) {
            d[e.v()] = d[e.u()] + e.w();
            pi[e.v()] = e.u();
            return true;
        }
        return false;
    }

    /** CLRS BELLMAN-FORD(G, w, s). Returns false iff a negative cycle is reachable; fills d and pi. */
    public static boolean bellmanFord(int n, List<Edge> edges, int s, long[] d, int[] pi) {
        Arrays.fill(d, INF);                            // INITIALIZE-SINGLE-SOURCE
        Arrays.fill(pi, -1);
        d[s] = 0;
        for (int i = 1; i < n; i++)
            for (Edge e : edges) relax(e, d, pi);
        for (Edge e : edges)
            if (d[e.u()] != INF && d[e.u()] + e.w() < d[e.v()]) return false;
        return true;
    }

    /** One more pass on copies; walk n steps back along pi from the last relaxed vertex; list the cycle. */
    static List<Integer> findNegativeCycle(int n, List<Edge> edges, long[] d0, int[] pi0) {
        long[] d = d0.clone();
        int[] pi = pi0.clone();
        int x = -1;
        for (Edge e : edges) if (relax(e, d, pi)) x = e.v();
        if (x < 0) return null;
        for (int i = 0; i < n; i++) x = pi[x];
        List<Integer> cyc = new ArrayList<>();
        cyc.add(x);
        for (int y = pi[x]; y != x; y = pi[y]) cyc.add(y);
        Collections.reverse(cyc);
        Collections.rotate(cyc, -cyc.indexOf(Collections.min(cyc)));
        return cyc;
    }

    /** CLRS constraint graph: edges (v_0, v_i, 0) for i = 1..n, then (v_i, v_j, b) per constraint. */
    public static List<Edge> constraintGraph(int nVars, List<Constraint> cons) {
        List<Edge> edges = new ArrayList<>();
        for (int i = 1; i <= nVars; i++) edges.add(new Edge(0, i, 0));
        for (Constraint c : cons) edges.add(new Edge(c.i(), c.j(), c.b()));
        return edges;
    }

    public static Solution solve(int nVars, List<Constraint> cons) {
        int n = nVars + 1;
        List<Edge> edges = constraintGraph(nVars, cons);
        long[] d = new long[n];
        int[] pi = new int[n];
        if (bellmanFord(n, edges, 0, d, pi)) return new Solution(true, d, null);
        return new Solution(false, null, findNegativeCycle(n, edges, d, pi));
    }

    // ------------------------------------------------------------- real problem
    /** Job names (index 0 is the source v0), constraints and rule texts in file order. */
    public static final class Batch {
        public final List<String> jobs = new ArrayList<>(List.of("v0"));
        public final List<Constraint> cons = new ArrayList<>();
        public final List<String> rules = new ArrayList<>();

        int var(String name) {
            if (!jobs.contains(name)) jobs.add(name);
            return jobs.indexOf(name);
        }
    }

    static Batch load(Path csv) throws IOException {
        Batch b = new Batch();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",", 4);            // x, y, b, rule  means  x - y <= b
            int j = b.var(f[0].trim()), i = b.var(f[1].trim());
            b.cons.add(new Constraint(j, i, Long.parseLong(f[2].trim())));
            b.rules.add(f[3].trim());
        }
        return b;
    }

    static String clock(int start, long offset) {
        long t = Math.floorMod(start + offset, 24 * 60);
        return String.format("%02d:%02d", t / 60, t % 60);
    }

    public static void main(String[] args) throws IOException {
        Batch b = load(Path.of(args.length > 0 ? args[0] : "../data/batch_constraints.csv"));
        int n = b.jobs.size() - 1;
        System.out.println("Jobs: " + n + ", constraints: " + b.cons.size() + " (constraint graph: " + (n + 1)
                + " vertices, " + constraintGraph(n, b.cons).size() + " edges)");
        Solution s = solve(n, b.cons);
        if (!s.feasible()) {
            StringBuilder c = new StringBuilder();
            for (int v : s.cycle()) c.append(b.jobs.get(v)).append(" -> ");
            System.out.println("Feasible: no; contradictory cycle: " + c + b.jobs.get(s.cycle().get(0)));
            return;
        }
        long[] x = s.x();
        System.out.println("Feasible: yes");
        StringBuilder sb = new StringBuilder();
        long min = 0;
        for (int v = 1; v <= n; v++) {
            sb.append(v > 1 ? ", " : "").append(b.jobs.get(v)).append(' ').append(x[v]);
            min = Math.min(min, x[v]);
        }
        System.out.println("Bellman-Ford solution x = d: " + sb);
        long shift = -min;
        sb = new StringBuilder();
        for (int v = 1; v <= n; v++) sb.append(v > 1 ? ", " : "").append(b.jobs.get(v)).append(' ').append(x[v] + shift);
        System.out.println("Shifted by +" + shift + ": " + sb);
        List<Integer> order = new ArrayList<>();
        for (int v = 1; v <= n; v++) order.add(v);
        order.sort((p, q) -> x[p] != x[q] ? Long.compare(x[p], x[q]) : Integer.compare(p, q));
        sb = new StringBuilder();
        for (int v : order) sb.append(sb.length() > 0 ? ", " : "").append(b.jobs.get(v)).append(' ').append(clock(22 * 60, x[v] + shift));
        System.out.println("Schedule from 22:00: " + sb);
    }
}
