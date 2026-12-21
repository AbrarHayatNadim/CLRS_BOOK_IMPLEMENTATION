import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.function.ToIntFunction;

/**
 * Radix sort (CLRS 4th ed., Section 8.3): bundle deposited cheques by the 3-digit
 * branch code of the paying branch. One stable counting-sort pass per digit,
 * least significant digit first. Θ(d(n + b)).
 *
 * Run: javac RadixSort.java && java RadixSort ../data/cheques.csv
 */
public final class RadixSort {
    public record Cheque(String id, int branch) { }

    public static final int DIGITS = 3;

    private RadixSort() { }

    static int digit(int x, int i, int base) {
        for (int k = 0; k < i; k++) x /= base;
        return x % base;
    }

    /** Stable COUNTING-SORT of a on digit i (CLRS Section 8.2). */
    @SuppressWarnings("unchecked")
    static <T> T[] countingSortByDigit(T[] a, int i, ToIntFunction<? super T> key, int base) {
        int[] c = new int[base];
        for (T x : a) c[digit(key.applyAsInt(x), i, base)]++;
        for (int v = 1; v < base; v++) c[v] += c[v - 1];
        T[] b = (T[]) java.lang.reflect.Array.newInstance(a.getClass().getComponentType(), a.length);
        for (int j = a.length - 1; j >= 0; j--) {          // back to front: stable
            int dv = digit(key.applyAsInt(a[j]), i, base);
            b[c[dv] - 1] = a[j];
            c[dv]--;
        }
        return b;
    }

    /** CLRS RADIX-SORT(A, n, d); passes (optional) receives the array after each digit. */
    public static <T> T[] sort(T[] a, int d, ToIntFunction<? super T> key, int base, List<T[]> passes) {
        long limit = 1;
        for (int k = 0; k < d; k++) limit *= base;
        for (T x : a) {
            int kx = key.applyAsInt(x);
            if (kx < 0 || kx >= limit) throw new IllegalArgumentException("key " + kx + " has more than " + d + " digits");
        }
        for (int i = 0; i < d; i++) {                      // least significant digit first
            a = countingSortByDigit(a, i, key, base);
            if (passes != null) passes.add(a.clone());
        }
        return a;
    }

    static List<Cheque> load(Path csv) throws IOException {
        List<Cheque> out = new ArrayList<>();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",");
            out.add(new Cheque(f[0], Integer.parseInt(f[1])));
        }
        return out;
    }

    public static void main(String[] args) throws IOException {
        Cheque[] cq = load(Path.of(args.length > 0 ? args[0] : "../data/cheques.csv")).toArray(new Cheque[0]);
        List<Cheque[]> passes = new ArrayList<>();
        Cheque[] out = sort(cq, DIGITS, Cheque::branch, 10, passes);
        for (int i = 0; i < passes.size(); i++) {
            List<String> s = new ArrayList<>();
            for (Cheque c : passes.get(i)) s.add(String.format("%03d", c.branch()));
            System.out.println("After pass " + (i + 1) + ": " + String.join(" ", s));
        }
        List<String> s = new ArrayList<>();
        for (Cheque c : out) s.add(String.format("%03d %s", c.branch(), c.id()));
        System.out.println("Bundles: " + String.join(", ", s));
        System.out.println("Passes: " + DIGITS + "  Digit operations d(n + b) = " + DIGITS * (cq.length + 10));
    }
}
