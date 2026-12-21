import java.io.IOException;
import java.math.BigDecimal;
import java.math.RoundingMode;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;

/**
 * Bellman-Ford (CLRS 4th ed., Section 22.1): spot a currency-arbitrage loop in a table of
 * foreign-exchange quotes. With w(u, v) = -ln(rate), a loop whose rates multiply to more than 1
 * is a negative-weight cycle, which BELLMAN-FORD detects in Theta(V E) time.
 *
 * Shared conventions with the Python version: vertices are numbered by first appearance in the
 * file, edges are relaxed in file order, and weights are integers
 * w = floor(-ln(rate) * 1e6 + 0.5) so every sum is exact. INF = Long.MAX_VALUE, pi = -1 is NIL.
 *
 * Run: javac BellmanFord.java && java BellmanFord ../data/fx_quotes.csv
 */
public final class BellmanFord {
    public static final long INF = Long.MAX_VALUE;
    public static final long SCALE = 1_000_000L;

    /** Directed edge u -> v with integer weight w. */
    public record Edge(int u, int v, long w) { }

    /** Result of BELLMAN-FORD: ok is false iff a negative cycle is reachable from s. */
    public record Result(boolean ok, long[] d, int[] pi) { }

    private BellmanFord() { }

    /** CLRS: INITIALIZE-SINGLE-SOURCE(G, s). */
    static void initializeSingleSource(long[] d, int[] pi, int s) {
        Arrays.fill(d, INF);
        Arrays.fill(pi, -1);
        d[s] = 0;
    }

    /** CLRS: RELAX(u, v, w). Returns true if v.d improved. */
    static boolean relax(Edge e, long[] d, int[] pi) {
        if (d[e.u()] != INF && d[e.u()] + e.w() < d[e.v()]) {
            d[e.v()] = d[e.u()] + e.w();
            pi[e.v()] = e.u();
            return true;
        }
        return false;
    }

    /** CLRS BELLMAN-FORD(G, w, s). */
    public static Result bellmanFord(int n, List<Edge> edges, int s) {
        long[] d = new long[n];
        int[] pi = new int[n];
        initializeSingleSource(d, pi, s);
        for (int i = 1; i < n; i++)                     // |V| - 1 passes
            for (Edge e : edges) relax(e, d, pi);       // every edge, in file order
        for (Edge e : edges)                            // check: can any edge still relax?
            if (d[e.u()] != INF && d[e.u()] + e.w() < d[e.v()]) return new Result(false, d, pi);
        return new Result(true, d, pi);
    }

    /** One more relaxation pass on copies; walk n steps back along pi from the last relaxed vertex
     *  to land on a negative cycle. Returns it in forward order starting at its smallest vertex, or null. */
    public static List<Integer> findNegativeCycle(int n, List<Edge> edges, long[] d0, int[] pi0) {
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

    /** Total weight around the loop, using the lightest edge for each hop. */
    public static long cycleWeight(List<Edge> edges, List<Integer> cyc) {
        long sum = 0;
        for (int k = 0; k < cyc.size(); k++) {
            int a = cyc.get(k), b = cyc.get((k + 1) % cyc.size());
            long best = INF;
            for (Edge e : edges) if (e.u() == a && e.v() == b) best = Math.min(best, e.w());
            sum += best;
        }
        return sum;
    }

    // ------------------------------------------------------------- real problem
    /** w = -ln(rate) in millionths, rounded half up (same formula as Python). */
    public static long weight(String rate) {
        return (long) Math.floor(-Math.log(Double.parseDouble(rate)) * SCALE + 0.5);
    }

    /** Integer millionths -> "-1.4960" with 4 decimals, by integer rounding (half up). */
    public static String fmt(long micro) {
        if (micro == INF) return "inf";
        long q = (Math.abs(micro) + 50) / 100;
        return (micro < 0 && q != 0 ? "-" : "") + (q / 10000) + "." + String.format("%04d", q % 10000);
    }

    /** Currencies, edges and the quoted rate text of each edge (file order). */
    public static final class Market {
        public final List<String> names = new ArrayList<>();
        public final List<Edge> edges = new ArrayList<>();
        public final List<String> rates = new ArrayList<>();

        int vertex(String name) {
            if (!names.contains(name)) names.add(name);
            return names.indexOf(name);
        }
    }

    static Market load(Path csv) throws IOException {
        Market m = new Market();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",");
            int u = m.vertex(f[0].trim()), v = m.vertex(f[1].trim());
            m.edges.add(new Edge(u, v, weight(f[2].trim())));
            m.rates.add(f[2].trim());
        }
        return m;
    }

    /** Exact product of the quoted rates around the loop (best quote for each hop). */
    static BigDecimal loopProduct(Market m, List<Integer> cyc) {
        BigDecimal p = BigDecimal.ONE;
        for (int k = 0; k < cyc.size(); k++) {
            int a = cyc.get(k), b = cyc.get((k + 1) % cyc.size());
            BigDecimal best = null;
            for (int i = 0; i < m.edges.size(); i++) {
                Edge e = m.edges.get(i);
                if (e.u() == a && e.v() == b) {
                    BigDecimal r = new BigDecimal(m.rates.get(i));
                    if (best == null || r.compareTo(best) > 0) best = r;
                }
            }
            p = p.multiply(best);
        }
        return p;
    }

    public static void main(String[] args) throws IOException {
        Market m = load(Path.of(args.length > 0 ? args[0] : "../data/fx_quotes.csv"));
        int n = m.names.size(), s = m.names.indexOf("MYR");
        System.out.println("Quotes: " + m.edges.size() + " between " + n + " currencies (illustrative rates)");
        Result r = bellmanFord(n, m.edges, s);
        if (r.ok()) {
            System.out.println("Bellman-Ford from MYR: no negative cycle, no arbitrage");
            for (int v = 0; v < n; v++) System.out.println("  d(" + m.names.get(v) + ") = " + fmt(r.d()[v]));
            return;
        }
        List<Integer> cyc = findNegativeCycle(n, m.edges, r.d(), r.pi());
        BigDecimal p = loopProduct(m, cyc);
        BigDecimal gain = p.subtract(BigDecimal.ONE).multiply(BigDecimal.valueOf(100)).setScale(3, RoundingMode.HALF_UP);
        StringBuilder loop = new StringBuilder();
        for (int v : cyc) loop.append(m.names.get(v)).append(" -> ");
        loop.append(m.names.get(cyc.get(0)));
        System.out.println("Bellman-Ford from MYR: negative cycle found");
        System.out.println("Arbitrage loop: " + loop);
        System.out.println("Cycle weight: " + fmt(cycleWeight(m.edges, cyc)) + " (sum of -ln(rate))");
        System.out.println("Product of rates: " + p.setScale(6, RoundingMode.HALF_UP).toPlainString()
                + " (gain " + gain.toPlainString() + "% per loop)");
    }
}
