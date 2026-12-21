import java.io.IOException;
import java.math.BigDecimal;
import java.math.RoundingMode;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * MOVE-TO-FRONT self-organising list (CLRS 4th ed., Section 27.2) for a banking app's saved-payee list.
 * Access at position i costs i, each adjacent transposition costs 1, so MTF pays 2i - 1 per request.
 * Compared with the static list, the best static list (hindsight, set-up swaps counted) and the exact offline
 * optimum (DP over all list orders). CLRS: MTF is 4-competitive.
 *
 * Run: javac MoveToFront.java && java MoveToFront ../data/payees.json
 */
public final class MoveToFront {
    private MoveToFront() { }

    /** {access cost, transpositions}; fills history with the list after each request. */
    public static long[] moveToFront(List<String> initial, List<String> requests, List<List<String>> history) {
        List<String> l = new ArrayList<>(initial);
        long access = 0, swaps = 0;
        for (String x : requests) {
            int i = l.indexOf(x);                       // search: cost i + 1
            access += i + 1;
            l.add(0, l.remove(i));                      // move to front: i transpositions
            swaps += i;
            if (history != null) history.add(new ArrayList<>(l));
        }
        return new long[] { access, swaps };
    }

    public static long staticCost(List<String> order, List<String> requests) {
        long c = 0;
        for (String x : requests) c += order.indexOf(x) + 1;
        return c;
    }

    /** Kendall tau distance between two orders of the same items. */
    public static int inversions(List<String> a, List<String> b) {
        int n = a.size(), inv = 0;
        int[] seq = new int[n];
        for (int i = 0; i < n; i++) seq[i] = b.indexOf(a.get(i));
        for (int i = 0; i < n; i++) for (int j = i + 1; j < n; j++) if (seq[i] > seq[j]) inv++;
        return inv;
    }

    /** All permutations in the same (lexicographic-by-position) order as Python's itertools.permutations. */
    public static List<List<String>> permutations(List<String> items) {
        List<List<String>> out = new ArrayList<>();
        permute(items, new ArrayList<>(), new boolean[items.size()], out);
        return out;
    }

    private static void permute(List<String> items, List<String> cur, boolean[] used, List<List<String>> out) {
        if (cur.size() == items.size()) { out.add(new ArrayList<>(cur)); return; }
        for (int i = 0; i < items.size(); i++) {
            if (used[i]) continue;
            used[i] = true; cur.add(items.get(i));
            permute(items, cur, used, out);
            cur.remove(cur.size() - 1); used[i] = false;
        }
    }

    /** Returns {cost, index of best permutation}; ties go to the earliest permutation. */
    public static Object[] bestStatic(List<String> initial, List<String> requests) {
        long best = Long.MAX_VALUE;
        List<String> order = null;
        for (List<String> p : permutations(initial)) {
            long c = inversions(initial, p) + staticCost(p, requests);
            if (c < best) { best = c; order = p; }
        }
        return new Object[] { best, order };
    }

    /** Exact offline optimum: optional set-up swaps, then per request pay the position and rearrange freely at the cost of the inversions. */
    public static long offlineOpt(List<String> initial, List<String> requests) {
        List<List<String>> perms = permutations(initial);
        int m = perms.size();
        Map<List<String>, Integer> index = new HashMap<>();
        for (int k = 0; k < m; k++) index.put(perms.get(k), k);
        int[][] dist = new int[m][m];
        for (int a = 0; a < m; a++) for (int b = 0; b < m; b++) dist[a][b] = inversions(perms.get(a), perms.get(b));
        int start = index.get(initial);
        long[] cost = new long[m];
        for (int b = 0; b < m; b++) cost[b] = dist[start][b];
        if (requests.isEmpty()) return 0;
        for (String x : requests) {
            long[] next = new long[m];
            java.util.Arrays.fill(next, Long.MAX_VALUE);
            for (int a = 0; a < m; a++) {
                long ca = cost[a] + perms.get(a).indexOf(x) + 1;
                for (int b = 0; b < m; b++) next[b] = Math.min(next[b], ca + dist[a][b]);
            }
            cost = next;
        }
        long best = Long.MAX_VALUE;
        for (long c : cost) best = Math.min(best, c);
        return best;
    }

    static List<String> strings(String json, String key) {
        int i = json.indexOf("\"" + key + "\"");
        int a = json.indexOf('[', i), b = json.indexOf(']', a);
        List<String> out = new ArrayList<>();
        Matcher m = Pattern.compile("\"([^\"]*)\"").matcher(json.substring(a, b));
        while (m.find()) out.add(m.group(1));
        return out;
    }

    static String fmt(double x, int d) { return new BigDecimal(x).setScale(d, RoundingMode.HALF_EVEN).toPlainString(); }

    public static void main(String[] args) throws IOException {
        String json = Files.readString(Path.of(args.length > 0 ? args[0] : "../data/payees.json"));
        List<String> l0 = strings(json, "initial_list"), req = strings(json, "requests");
        List<List<String>> hist = new ArrayList<>();
        long[] c = moveToFront(l0, req, hist);
        long mtf = c[0] + c[1];
        Object[] bs = bestStatic(l0, req);
        @SuppressWarnings("unchecked") List<String> order = (List<String>) bs[1];
        long opt = offlineOpt(l0, req);
        System.out.println("MOVE-TO-FRONT: cost " + mtf + " (access " + c[0] + " + transpositions " + c[1] + "); final list "
                + String.join(", ", hist.get(hist.size() - 1)));
        System.out.println("Static initial list: cost " + staticCost(l0, req));
        System.out.println("Best static list (" + String.join(", ", order) + "): cost " + bs[0] + " including "
                + inversions(l0, order) + " setup swaps");
        System.out.println("Offline optimum: cost " + opt + "; MTF / OPT = " + fmt((double) mtf / opt, 3) + " (CLRS bound: 4)");
    }
}
