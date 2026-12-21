import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.StringJoiner;

/**
 * Gale-Shapley algorithm for stable marriage (CLRS 4th ed., Section 25.2): match residents to hospitals
 * (one position each). Residents propose in order of preference; a hospital keeps the better of its current
 * resident and the new proposer. O(n^2) proposals at most; the result is stable and resident-optimal.
 *
 * Shared conventions with the Python version: free residents wait in a FIFO queue, initially in file order;
 * a rejected or dropped resident goes to the back.
 *
 * Run: javac GaleShapley.java && java GaleShapley ../data/preferences.csv
 */
public final class GaleShapley {
    static final int NIL = -1;

    /** partner[p] = receiver matched to proposer p; proposals made; events "engage/switch/reject p h other". */
    public record Result(int[] partner, int proposals, List<String> events) { }

    public record Instance(List<String> residents, List<String> hospitals, int[][] prefRes, int[][] prefHosp) { }

    private GaleShapley() { }

    /** CLRS GALE-SHAPLEY with the p side proposing. */
    public static Result galeShapley(int[][] prefP, int[][] prefR) {
        int n = prefP.length;
        int[][] rank = new int[n][n];                         // rank[h][p], 0 = best
        for (int h = 0; h < n; h++) for (int k = 0; k < n; k++) rank[h][prefR[h][k]] = k;
        int[] next = new int[n], partnerP = new int[n], partnerR = new int[n];
        Arrays.fill(partnerP, NIL);
        Arrays.fill(partnerR, NIL);
        ArrayDeque<Integer> free = new ArrayDeque<>();
        for (int p = 0; p < n; p++) free.add(p);
        int proposals = 0;
        List<String> ev = new ArrayList<>();
        while (!free.isEmpty()) {
            int p = free.poll();
            int h = prefP[p][next[p]++];                      // best receiver not yet proposed to
            proposals++;
            int cur = partnerR[h];
            if (cur == NIL) { partnerP[p] = h; partnerR[h] = p; ev.add("engage " + p + " " + h + " -1"); }
            else if (rank[h][p] < rank[h][cur]) {             // h trades up; cur becomes free
                partnerP[p] = h; partnerR[h] = p; partnerP[cur] = NIL; free.add(cur);
                ev.add("switch " + p + " " + h + " " + cur);
            } else { free.add(p); ev.add("reject " + p + " " + h + " " + cur); }
        }
        return new Result(partnerP, proposals, ev);
    }

    /** Number of blocking pairs (0 for a stable matching). */
    public static int blockingPairs(int[][] prefP, int[][] prefR, int[] partnerP) {
        int n = prefP.length, count = 0;
        int[] partnerR = new int[n];
        for (int p = 0; p < n; p++) partnerR[partnerP[p]] = p;
        for (int p = 0; p < n; p++)
            for (int h : prefP[p]) {
                if (h == partnerP[p]) break;
                if (indexOf(prefR[h], p) < indexOf(prefR[h], partnerR[h])) count++;
            }
        return count;
    }

    static int indexOf(int[] a, int x) { for (int i = 0; i < a.length; i++) if (a[i] == x) return i; return -1; }

    static Instance load(Path csv) throws IOException {
        List<String[]> rows = new ArrayList<>();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) if (!line.isBlank()) rows.add(line.split(","));
        List<String> res = new ArrayList<>(), hos = new ArrayList<>();
        for (String[] r : rows) (r[0].equals("resident") ? res : hos).add(r[1]);
        int[][] pr = new int[res.size()][], ph = new int[hos.size()][];
        for (String[] r : rows) {
            String[] names = r[2].trim().split("\\s+");
            int[] idx = new int[names.length];
            boolean isRes = r[0].equals("resident");
            for (int k = 0; k < names.length; k++) idx[k] = (isRes ? hos : res).indexOf(names[k]);
            if (isRes) pr[res.indexOf(r[1])] = idx; else ph[hos.indexOf(r[1])] = idx;
        }
        return new Instance(res, hos, pr, ph);
    }

    public static void main(String[] args) throws IOException {
        Instance in = load(Path.of(args.length > 0 ? args[0] : "../data/preferences.csv"));
        Result r = galeShapley(in.prefRes(), in.prefHosp());
        StringJoiner m = new StringJoiner(", "), ch = new StringJoiner(" ");
        for (int p = 0; p < r.partner().length; p++) {
            m.add(in.residents().get(p) + "->" + in.hospitals().get(r.partner()[p]));
            ch.add(String.valueOf(indexOf(in.prefRes()[p], r.partner()[p]) + 1));
        }
        System.out.println("Matching: " + m);
        System.out.println("Proposals: " + r.proposals() + "  Resident's choice obtained: " + ch + "  Blocking pairs: "
                + blockingPairs(in.prefRes(), in.prefHosp(), r.partner()));
    }
}
