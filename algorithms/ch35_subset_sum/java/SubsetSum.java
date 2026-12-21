import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

/**
 * EXACT-SUBSET-SUM, TRIM and APPROX-SUBSET-SUM (CLRS 4th ed., Section 35.5): payment reconciliation.
 * Find which open invoices a lump-sum bank deposit settles: the largest subset sum not above the
 * deposit. The exact lists can grow exponentially; trimming with delta = eps/2n keeps them short and
 * gives (1 + eps) z* >= y* (Theorem 35.8). The (1 + delta) test uses exact integer arithmetic,
 * delta = p/q: keep y if y*q > last*(q + p), matching the Python Fraction version.
 *
 * Run: javac SubsetSum.java && java SubsetSum ../data/open_invoices.csv ../data/deposit.csv
 */
public final class SubsetSum {
    /** A subset sum and the indices of the invoices that form it. */
    public record Entry(long sum, List<Integer> idx) { }

    public record Result(Entry best, List<Integer> sizes) { }

    public record Case(long deposit, long epsNum, long epsDen, List<String> ids, long[] amounts) { }

    private SubsetSum() { }

    /** CLRS MERGE-LISTS: sorted merge, duplicate sums dropped (first kept). */
    static List<Entry> mergeLists(List<Entry> a, List<Entry> b) {
        List<Entry> out = new ArrayList<>();
        int i = 0, j = 0;
        while (i < a.size() || j < b.size()) {
            Entry e = (j == b.size() || (i < a.size() && a.get(i).sum() <= b.get(j).sum())) ? a.get(i++) : b.get(j++);
            if (out.isEmpty() || out.get(out.size() - 1).sum() != e.sum()) out.add(e);
        }
        return out;
    }

    /** CLRS TRIM(L, delta) with delta = p/q. */
    static List<Entry> trim(List<Entry> l, long p, long q) {
        List<Entry> out = new ArrayList<>();
        if (l.isEmpty()) return out;
        out.add(l.get(0));
        long last = l.get(0).sum();
        for (int i = 1; i < l.size(); i++) {
            long y = l.get(i).sum();
            if (Math.multiplyExact(y, q) > Math.multiplyExact(last, q + p)) { out.add(l.get(i)); last = y; }
        }
        return out;
    }

    /** Shared loop; p < 0 means no trimming (EXACT-SUBSET-SUM). */
    static Result run(long[] s, long t, long p, long q) {
        List<Entry> l = new ArrayList<>();
        l.add(new Entry(0, List.of()));                          // L_0 = <0>
        List<Integer> sizes = new ArrayList<>();
        for (int i = 0; i < s.length; i++) {                     // for i = 1 to n
            List<Entry> plus = new ArrayList<>();
            for (Entry e : l) {
                List<Integer> idx = new ArrayList<>(e.idx());
                idx.add(i);
                plus.add(new Entry(e.sum() + s[i], idx));        // L_{i-1} + x_i
            }
            List<Entry> merged = mergeLists(l, plus);
            if (p >= 0) merged = trim(merged, p, q);
            List<Entry> kept = new ArrayList<>();
            for (Entry e : merged) if (e.sum() <= t) kept.add(e); // remove elements greater than t
            sizes.add(kept.size());
            l = kept;
        }
        return new Result(l.get(l.size() - 1), sizes);
    }

    public static Result exactSubsetSum(long[] s, long t) { return run(s, t, -1, 1); }

    /** APPROX-SUBSET-SUM with eps = epsNum/epsDen and delta = eps / 2n. */
    public static Result approxSubsetSum(long[] s, long t, long epsNum, long epsDen) {
        int n = Math.max(s.length, 1);
        return run(s, t, epsNum, epsDen * 2 * n);
    }

    public static long bruteForce(long[] s, long t) {
        long best = 0;
        for (int mask = 0; mask < (1 << s.length); mask++) {
            long sum = 0;
            for (int i = 0; i < s.length; i++) if ((mask >> i & 1) == 1) sum += s[i];
            if (sum <= t && sum > best) best = sum;
        }
        return best;
    }

    static Case load(Path invoices, Path deposit) throws IOException {
        List<String> lines = Files.readAllLines(invoices);
        List<String> ids = new ArrayList<>();
        List<Long> amounts = new ArrayList<>();
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",");
            ids.add(f[0]);
            amounts.add(Long.parseLong(f[2]));
        }
        String[] d = Files.readAllLines(deposit).get(1).split(",");
        String[] eps = d[1].split("/");
        return new Case(Long.parseLong(d[0]), Long.parseLong(eps[0]), Long.parseLong(eps[1]), ids,
                amounts.stream().mapToLong(Long::longValue).toArray());
    }

    static String names(List<String> ids, Entry e) {
        List<String> out = new ArrayList<>();
        for (int i : e.idx()) out.add(ids.get(i));
        return String.join(" + ", out);
    }

    public static void main(String[] args) throws IOException {
        Case c = load(Path.of(args.length > 0 ? args[0] : "../data/open_invoices.csv"),
                Path.of(args.length > 1 ? args[1] : "../data/deposit.csv"));
        Result ex = exactSubsetSum(c.amounts(), c.deposit());
        Result ap = approxSubsetSum(c.amounts(), c.deposit(), c.epsNum(), c.epsDen());
        System.out.println("Deposit RM " + c.deposit() + ", " + c.amounts().length + " open invoices, eps = " + c.epsNum() + "/" + c.epsDen());
        System.out.println("Exact: RM " + ex.best().sum() + " = " + names(c.ids(), ex.best()) + " | list sizes " + ex.sizes());
        System.out.println("Approx: RM " + ap.best().sum() + " = " + names(c.ids(), ap.best()) + " | list sizes " + ap.sizes());
        System.out.println("Brute force optimum: RM " + bruteForce(c.amounts(), c.deposit()));
        System.out.printf("Ratio optimum/approx: %.4f (guarantee <= 1 + eps = %.2f)%n",
                (double) ex.best().sum() / ap.best().sum(), 1 + (double) c.epsNum() / c.epsDen());
    }
}
