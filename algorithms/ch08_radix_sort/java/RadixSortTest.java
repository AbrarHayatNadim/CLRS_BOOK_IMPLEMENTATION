import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java RadixSortTest */
public final class RadixSortTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    public static void main(String[] args) throws Exception {
        check(RadixSort.sort(new Integer[0], 3, x -> x, 10, null).length == 0, "empty");
        check(Arrays.equals(RadixSort.sort(new Integer[] { 7 }, 3, x -> x, 10, null), new Integer[] { 7 }), "one item");
        check(Arrays.equals(RadixSort.sort(new Integer[] { 5, 5, 5 }, 1, x -> x, 10, null), new Integer[] { 5, 5, 5 }), "duplicates");
        check(Arrays.equals(RadixSort.sort(new Integer[] { 100, 1, 10, 0 }, 3, x -> x, 10, null), new Integer[] { 0, 1, 10, 100 }), "short keys");
        boolean threw = false;
        try { RadixSort.sort(new Integer[] { 1000 }, 3, x -> x, 10, null); } catch (IllegalArgumentException e) { threw = true; }
        check(threw, "rejects too many digits");
        check(RadixSort.digit(507, 0, 10) == 7 && RadixSort.digit(507, 1, 10) == 0 && RadixSort.digit(507, 2, 10) == 5, "digit");

        Random rng = new Random(15);
        for (int n = 0; n < 80; n++) {
            int d = 1 + rng.nextInt(5), lim = (int) Math.pow(10, d);
            Integer[] a = new Integer[n];
            for (int i = 0; i < n; i++) a[i] = rng.nextInt(lim);
            Integer[] e = a.clone(); Arrays.sort(e);
            check(Arrays.equals(RadixSort.sort(a, d, x -> x, 10, null), e), "random n=" + n);
        }
        Integer[] w = new Integer[200];
        for (int i = 0; i < 200; i++) w[i] = rng.nextInt(1 << 16);
        Integer[] we = w.clone(); Arrays.sort(we);
        check(Arrays.equals(RadixSort.sort(w, 2, x -> x, 256, null), we), "base 256");

        int[][] st = { { 3, 0 }, { 13, 1 }, { 23, 2 }, { 3, 3 } };
        int[][] sb = RadixSort.countingSortByDigit(st, 0, p -> p[0], 10);
        check(sb[0] == st[0] && sb[1] == st[1] && sb[2] == st[2] && sb[3] == st[3], "digit pass is stable");

        RadixSort.Cheque[] cq = RadixSort.load(Path.of("../data/cheques.csv")).toArray(new RadixSort.Cheque[0]);
        List<RadixSort.Cheque[]> passes = new ArrayList<>();
        RadixSort.Cheque[] out = RadixSort.sort(cq, RadixSort.DIGITS, RadixSort.Cheque::branch, 10, passes);
        check(Arrays.toString(Arrays.stream(passes.get(0)).mapToInt(RadixSort.Cheque::branch).toArray())
                .equals("[861, 132, 132, 503, 864, 507, 238, 129]"), "after pass 1");
        check(String.join(",", Arrays.stream(out).map(RadixSort.Cheque::id).toList())
                .equals("CQ4,CQ2,CQ8,CQ7,CQ5,CQ1,CQ6,CQ3"), "cheque bundles");
        System.out.println("All " + passed + " checks passed.");
    }
}
