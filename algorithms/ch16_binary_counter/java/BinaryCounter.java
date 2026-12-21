import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

/**
 * Binary counter INCREMENT with amortized analysis (CLRS 4th ed., Sections 16.1-16.3): an ATM's
 * transaction counter is a k-bit flash register; each bit write wears the chip. n increments from
 * zero flip fewer than 2n bits. A[0] is the low-order bit.
 *
 * Run: javac BinaryCounter.java && java BinaryCounter ../data/atm_withdrawals.csv
 */
public final class BinaryCounter {
    public static final int K = 6;
    final int k;
    final int[] a;
    final int[] flipsPerBit;
    final List<Integer> costs = new ArrayList<>();
    final List<Integer> amortized = new ArrayList<>();

    public BinaryCounter(int k, int start) {
        if (k <= 0) throw new IllegalArgumentException("k must be positive");
        this.k = k;
        a = new int[k];
        flipsPerBit = new int[k];
        for (int i = 0; i < k; i++) a[i] = (start >> i) & 1;
    }

    public int value() { int v = 0; for (int i = 0; i < k; i++) v |= a[i] << i; return v; }
    public int ones() { return Arrays.stream(a).sum(); }       // potential Phi = credits stored

    /** CLRS INCREMENT(A, k); returns the number of bits flipped. */
    public int increment() {
        int phiBefore = ones(), cost = 0, i = 0;
        while (i < k && a[i] == 1) {        // reset trailing 1s: the carry ripples left
            a[i] = 0; flipsPerBit[i]++; cost++; i++;
        }
        if (i < k) { a[i] = 1; flipsPerBit[i]++; cost++; }   // else overflow wraps to 0
        costs.add(cost);
        amortized.add(cost + ones() - phiBefore);
        return cost;
    }

    public String bits() {
        StringBuilder sb = new StringBuilder();
        for (int i = k - 1; i >= 0; i--) sb.append(a[i]);
        return sb.toString();
    }

    public int totalCost() { return costs.stream().mapToInt(Integer::intValue).sum(); }

    static int countTransactions(Path csv) throws IOException {
        int n = 0;
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) if (!line.isBlank()) n++;
        return n;
    }

    public static void main(String[] args) throws IOException {
        int n = countTransactions(Path.of(args.length > 0 ? args[0] : "../data/atm_withdrawals.csv"));
        BinaryCounter c = new BinaryCounter(K, 0);
        for (int j = 0; j < n; j++) c.increment();
        int max = c.costs.stream().mapToInt(Integer::intValue).max().orElse(0);
        System.out.println("Increments: " + n + "  Bit flips: " + c.totalCost() + "  Bound 2n: " + 2 * n
                + "  Max single: " + max);
        System.out.println("Counter: " + c.bits() + " = " + c.value() + "  Flips per bit A[0.." + (K - 1) + "]: "
                + Arrays.toString(c.flipsPerBit));
    }
}
