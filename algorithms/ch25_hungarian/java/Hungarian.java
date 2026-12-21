import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.StringJoiner;

/**
 * Hungarian algorithm (CLRS 4th ed., Section 25.3) for the assignment problem: assign auditors to client sites
 * with minimum total travel cost. CLRS maximises weight with labels h; here w = -cost and y = -h, so labels
 * satisfy y(l) + y(r) <= cost(l, r) and the equality subgraph holds the pairs with zero slack. O(n^3).
 *
 * Shared conventions with the Python version: vertices are scanned in index order; the greedy matching gives
 * each l, in order, the first free r with slack 0; the BFS queue is FIFO.
 *
 * Run: javac Hungarian.java && java Hungarian ../data/travel_cost.csv
 */
public final class Hungarian {
    static final int NIL = -1;

    public record Result(int[] mateL, long total, long[] yl, long[] yr, int relabels) { }

    public record Instance(List<String> auditors, List<String> sites, long[][] cost) { }

    private Hungarian() { }

    public static Result solve(long[][] cost) {
        int n = cost.length;
        long[] yl = new long[n], yr = new long[n];
        for (int l = 0; l < n; l++) yl[l] = Arrays.stream(cost[l]).min().getAsLong();   // CLRS: l.h = max w
        int[] mateL = new int[n], mateR = new int[n];
        Arrays.fill(mateL, NIL);
        Arrays.fill(mateR, NIL);
        for (int l = 0; l < n; l++)                                   // greedy matching in G_y
            for (int r = 0; r < n; r++)
                if (cost[l][r] - yl[l] - yr[r] == 0 && mateR[r] == NIL) { mateL[l] = r; mateR[r] = l; break; }
        int relabels = 0, matched = 0;
        for (int x : mateL) if (x != NIL) matched++;
        while (matched < n) {                                         // FIND-AUGMENTING-PATH
            List<Integer> fl = new ArrayList<>();
            boolean[] inFR = new boolean[n];
            long[] sigma = new long[n];
            int[] pi = new int[n];
            Arrays.fill(sigma, Long.MAX_VALUE);
            Arrays.fill(pi, NIL);
            ArrayDeque<Integer> q = new ArrayDeque<>();
            for (int l = 0; l < n; l++) if (mateL[l] == NIL) addLeft(l, cost, yl, yr, fl, q, inFR, sigma, pi);
            int end = NIL;
            while (end == NIL) {
                if (!q.isEmpty()) {
                    int u = q.poll();
                    for (int r = 0; r < n; r++) {
                        if (inFR[r] || cost[u][r] - yl[u] - yr[r] != 0) continue;
                        pi[r] = u;
                        if (mateR[r] == NIL) { end = r; break; }
                        inFR[r] = true;
                        addLeft(mateR[r], cost, yl, yr, fl, q, inFR, sigma, pi);
                    }
                } else {                                              // relabel by delta
                    long delta = Long.MAX_VALUE;
                    for (int r = 0; r < n; r++) if (!inFR[r]) delta = Math.min(delta, sigma[r]);
                    for (int l : fl) yl[l] += delta;
                    for (int r = 0; r < n; r++) { if (inFR[r]) yr[r] -= delta; else sigma[r] -= delta; }
                    relabels++;
                    for (int r = 0; r < n; r++)
                        if (!inFR[r] && sigma[r] == 0) {
                            if (mateR[r] == NIL) { end = r; break; }
                            inFR[r] = true;
                            addLeft(mateR[r], cost, yl, yr, fl, q, inFR, sigma, pi);
                        }
                }
            }
            for (int r = end; r != NIL; ) {                           // M = M xor P
                int l = pi[r], next = mateL[l];
                mateL[l] = r;
                mateR[r] = l;
                r = next;
            }
            matched++;
        }
        long total = 0;
        for (int l = 0; l < n; l++) total += cost[l][mateL[l]];
        return new Result(mateL, total, yl, yr, relabels);
    }

    private static void addLeft(int l, long[][] cost, long[] yl, long[] yr, List<Integer> fl, ArrayDeque<Integer> q,
                                boolean[] inFR, long[] sigma, int[] pi) {
        fl.add(l);
        q.add(l);
        for (int r = 0; r < cost.length; r++) {
            long s = cost[l][r] - yl[l] - yr[r];
            if (!inFR[r] && s < sigma[r]) { sigma[r] = s; pi[r] = l; }
        }
    }

    static Instance load(Path csv) throws IOException {
        List<String> lines = new ArrayList<>(Files.readAllLines(csv));
        lines.removeIf(String::isBlank);
        String[] head = lines.get(0).split(",");
        List<String> sites = new ArrayList<>(Arrays.asList(head).subList(1, head.length)), auditors = new ArrayList<>();
        long[][] cost = new long[lines.size() - 1][];
        for (int i = 1; i < lines.size(); i++) {
            String[] x = lines.get(i).split(",");
            auditors.add(x[0]);
            cost[i - 1] = new long[x.length - 1];
            for (int j = 1; j < x.length; j++) cost[i - 1][j - 1] = Long.parseLong(x[j].trim());
        }
        return new Instance(auditors, sites, cost);
    }

    public static void main(String[] args) throws IOException {
        Instance in = load(Path.of(args.length > 0 ? args[0] : "../data/travel_cost.csv"));
        Result r = solve(in.cost());
        StringJoiner a = new StringJoiner(", ");
        for (int l = 0; l < r.mateL().length; l++)
            a.add(in.auditors().get(l) + "->" + in.sites().get(r.mateL()[l]) + " (" + in.cost()[l][r.mateL()[l]] + ")");
        System.out.println("Assignment: " + a);
        System.out.println("Total travel cost: RM " + r.total() + "  Label sum: " + (Arrays.stream(r.yl()).sum() + Arrays.stream(r.yr()).sum())
                + "  Relabels: " + r.relabels());
    }
}
