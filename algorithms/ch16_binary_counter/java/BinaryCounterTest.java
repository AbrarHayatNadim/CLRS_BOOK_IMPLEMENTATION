import java.nio.file.Path;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java BinaryCounterTest */
public final class BinaryCounterTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    public static void main(String[] args) throws Exception {
        BinaryCounter one = new BinaryCounter(1, 0);
        check(one.increment() == 1 && one.value() == 1, "k=1 first");
        check(one.increment() == 1 && one.value() == 0 && one.amortized.get(1) == 0, "k=1 overflow");
        BinaryCounter full = new BinaryCounter(4, 15);
        check(full.increment() == 4 && full.bits().equals("0000"), "all ones wrap");

        Random rng = new Random(40);
        for (int t = 0; t < 300; t++) {
            int k = 1 + rng.nextInt(10), start = rng.nextInt(1 << k), n = rng.nextInt(81);
            BinaryCounter c = new BinaryCounter(k, start);
            int phi0 = c.ones();
            boolean ok = true;
            for (int j = 1; j <= n; j++) {
                int phiB = c.ones(), cost = c.increment();
                int am = c.amortized.get(c.amortized.size() - 1);
                ok &= c.value() == (start + j) % (1 << k) && am <= 2 && am == cost + c.ones() - phiB;
                ok &= c.totalCost() <= 2 * j + phi0;
            }
            check(ok, "random " + t);
        }
        for (int k = 1; k <= 8; k++) {
            boolean ok = true;
            for (int n = 0; n < (1 << k); n++) {
                BinaryCounter c = new BinaryCounter(k, 0);
                for (int j = 0; j < n; j++) c.increment();
                for (int i = 0; i < k; i++) ok &= c.flipsPerBit[i] == (n >> i);
                ok &= n == 0 || c.totalCost() < 2 * n;
            }
            check(ok, "aggregate k=" + k);
        }
        for (int v = 0; v < 64; v++) {
            BinaryCounter c = new BinaryCounter(6, v);
            check(c.increment() == Integer.bitCount(v ^ ((v + 1) % 64)), "brute force v=" + v);
        }
        int n = BinaryCounter.countTransactions(Path.of("../data/atm_withdrawals.csv"));
        BinaryCounter c = new BinaryCounter(BinaryCounter.K, 0);
        for (int j = 0; j < n; j++) c.increment();
        check(n == 16 && c.totalCost() == 31 && c.value() == 16, "atm totals");
        check(c.bits().equals("010000") && c.flipsPerBit[0] == 16 && c.flipsPerBit[4] == 1, "atm bits");
        System.out.println("All " + passed + " checks passed.");
    }
}
