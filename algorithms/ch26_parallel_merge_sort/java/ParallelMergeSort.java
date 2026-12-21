import java.io.IOException;
import java.math.BigDecimal;
import java.math.RoundingMode;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

/**
 * P-MERGE-SORT with P-MERGE (CLRS 4th ed., Section 26.3): sort a payment gateway's log events by time and
 * return the exact work and span of the computation DAG (unit-cost model of the Python module: each
 * procedure instance's strand costs 1, plus 1 per FIND-SPLIT-POINT iteration; copy-back parallel for over
 * m elements costs work 2m - 1, span ceil(lg m) + 1).
 *
 * Run: javac ParallelMergeSort.java && java ParallelMergeSort ../data/gateway_events.csv
 */
public final class ParallelMergeSort {
    public record Event(int ms, String event) { }

    private ParallelMergeSort() { }

    static int ceilLg(long m) { return m > 1 ? 64 - Long.numberOfLeadingZeros(m - 1) : 0; }

    /** CLRS FIND-SPLIT-POINT: {first q in p..r+1 with x <= a[q], iterations}. */
    static <T> int[] findSplitPoint(T[] a, int p, int r, T x, Comparator<? super T> cmp) {
        int low = p, high = r + 1, it = 0;
        while (low < high) {
            it++;
            int mid = (low + high) >>> 1;
            if (cmp.compare(x, a[mid]) <= 0) high = mid; else low = mid + 1;
        }
        return new int[] { low, it };
    }

    static <T> long[] pMergeAux(T[] a, int p1, int r1, int p2, int r2, T[] b, int p3, Comparator<? super T> cmp) {
        if (p1 > r1 && p2 > r2) return new long[] { 1, 1 };
        if (r1 - p1 < r2 - p2) { int t = p1; p1 = p2; p2 = t; t = r1; r1 = r2; r2 = t; }   // longer run first
        int q1 = (p1 + r1) >>> 1;
        T x = a[q1];
        int[] split = findSplitPoint(a, p2, r2, x, cmp);
        int q2 = split[0], q3 = p3 + (q1 - p1) + (q2 - p2);
        b[q3] = x;
        long own = 1 + split[1];
        long[] c1 = pMergeAux(a, p1, q1 - 1, p2, q2 - 1, b, p3, cmp);     // spawn
        long[] c2 = pMergeAux(a, q1 + 1, r1, q2, r2, b, q3 + 1, cmp);     // call; sync
        return new long[] { own + c1[0] + c2[0], own + Math.max(c1[1], c2[1]) };
    }

    static <T> long[] pMerge(T[] a, int p, int q, int r, Comparator<? super T> cmp) {
        int m = r - p + 1;
        @SuppressWarnings("unchecked") T[] b = (T[]) new Object[m];
        long[] c = pMergeAux(a, p, q, q + 1, r, b, 0, cmp);
        for (int i = 0; i < m; i++) a[p + i] = b[i];                     // parallel for: copy back
        return new long[] { 1 + c[0] + (2L * m - 1), 1 + c[1] + ceilLg(m) + 1 };
    }

    /** CLRS P-MERGE-SORT on a[p..r]; returns {work, span}. */
    public static <T> long[] pMergeSort(T[] a, int p, int r, Comparator<? super T> cmp) {
        if (p >= r) return new long[] { 1, 1 };
        int q = (p + r) >>> 1;
        long[] left = pMergeSort(a, p, q, cmp);                           // spawn
        long[] right = pMergeSort(a, q + 1, r, cmp);                      // call; sync
        long[] m = pMerge(a, p, q, r, cmp);
        return new long[] { 1 + left[0] + right[0] + m[0], 1 + Math.max(left[1], right[1]) + m[1] };
    }

    public static <T> long[] sort(T[] a, Comparator<? super T> cmp) { return pMergeSort(a, 0, a.length - 1, cmp); }

    /** Same documented PRNG as Python: x = 6364136223846793005 x + 1442695040888963407 (mod 2^64); key = (x >>> 33) % mod. */
    public static Long[] lcgKeys(int n, long seed, long mod) {
        Long[] out = new Long[n];
        long x = seed;
        for (int i = 0; i < n; i++) {
            x = 6364136223846793005L * x + 1442695040888963407L;
            out[i] = (x >>> 33) % mod;
        }
        return out;
    }

    static List<Event> load(Path csv) throws IOException {
        List<Event> out = new ArrayList<>();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",", 2);
            out.add(new Event(Integer.parseInt(f[0].trim()), f[1].trim()));
        }
        return out;
    }

    static String fmt(double x, int d) { return new BigDecimal(x).setScale(d, RoundingMode.HALF_EVEN).toPlainString(); }

    public static void main(String[] args) throws IOException {
        Event[] ev = load(Path.of(args.length > 0 ? args[0] : "../data/gateway_events.csv")).toArray(new Event[0]);
        long[] c = sort(ev, Comparator.comparingInt(Event::ms));
        StringBuilder sb = new StringBuilder("Time order: ");
        for (int i = 0; i < ev.length; i++) sb.append(i > 0 ? ", " : "").append(ev[i].ms()).append(' ').append(ev[i].event());
        System.out.println(sb);
        System.out.println("n = " + ev.length + ": work " + c[0] + ", span " + c[1] + ", parallelism " + fmt((double) c[0] / c[1], 2));
        for (int n : new int[] { 1024, 16384 }) {
            Long[] keys = lcgKeys(n, 2026, 1_000_000);
            c = sort(keys, Comparator.naturalOrder());
            System.out.println("n = " + n + ": work " + c[0] + ", span " + c[1] + ", parallelism " + fmt((double) c[0] / c[1], 1));
        }
    }
}
