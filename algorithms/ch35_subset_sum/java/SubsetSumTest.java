import java.nio.file.Path;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java SubsetSumTest */
public final class SubsetSumTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    public static void main(String[] args) throws Exception {
        long[] clrs = { 104, 102, 201, 101 };
        check(SubsetSum.approxSubsetSum(clrs, 308, 2, 5).best().sum() == 302, "CLRS example approx 302");
        check(SubsetSum.exactSubsetSum(clrs, 308).best().sum() == 307, "CLRS example exact 307");
        check(SubsetSum.exactSubsetSum(new long[0], 10).best().sum() == 0, "no invoices");
        check(SubsetSum.exactSubsetSum(new long[] { 50 }, 10).best().sum() == 0, "nothing fits");
        check(SubsetSum.exactSubsetSum(new long[] { 5, 5, 5 }, 12).best().sum() == 10, "duplicates");
        Random rng = new Random(355);
        for (int k = 0; k < 400; k++) {
            int n = 1 + rng.nextInt(10);
            long[] s = new long[n];
            long total = 0;
            for (int i = 0; i < n; i++) { s[i] = 1 + rng.nextInt(1000); total += s[i]; }
            long t = 1 + (long) (rng.nextDouble() * total);
            int e = 1 + rng.nextInt(9);                                     // eps = e/10
            long opt = SubsetSum.bruteForce(s, t);
            SubsetSum.Entry ex = SubsetSum.exactSubsetSum(s, t).best();
            SubsetSum.Entry ap = SubsetSum.approxSubsetSum(s, t, e, 10).best();
            long sum = 0;
            for (int i : ap.idx()) sum += s[i];
            check(ex.sum() == opt, "exact = brute force k=" + k);
            check(sum == ap.sum() && ap.sum() <= t, "approx sum valid and <= t k=" + k);
            check(ap.sum() * 10 >= (10 - e) * opt, "z* >= (1 - eps) y* k=" + k);
            check(opt * 10 <= (10 + e) * ap.sum(), "y* <= (1 + eps) z* k=" + k);
        }
        SubsetSum.Case c = SubsetSum.load(Path.of("../data/open_invoices.csv"), Path.of("../data/deposit.csv"));
        SubsetSum.Result ex = SubsetSum.exactSubsetSum(c.amounts(), c.deposit());
        SubsetSum.Result ap = SubsetSum.approxSubsetSum(c.amounts(), c.deposit(), c.epsNum(), c.epsDen());
        check(ex.best().sum() == 7990 && SubsetSum.names(c.ids(), ex.best()).equals("INV-102 + INV-104 + INV-105 + INV-106"), "exact match");
        check(ex.sizes().equals(List.of(2, 4, 7, 14, 22, 43)), "exact list sizes");
        check(ap.best().sum() == 7890 && SubsetSum.names(c.ids(), ap.best()).equals("INV-103 + INV-104 + INV-105 + INV-106"), "approx match");
        check(ap.sizes().equals(List.of(2, 3, 3, 6, 6, 12)), "approx list sizes");
        System.out.println("All " + passed + " checks passed.");
    }
}
