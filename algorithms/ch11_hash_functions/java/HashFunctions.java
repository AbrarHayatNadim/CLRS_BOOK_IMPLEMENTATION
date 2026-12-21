import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.function.LongUnaryOperator;

/**
 * Hash functions (CLRS 4th ed., Section 11.3): spread account numbers across 8 database shards.
 * Division h(k) = k mod m, multiply-shift h(k) = (k*a mod 2^w) >>> (w - l), and the universal family
 * h_ab(k) = ((a k + b) mod p) mod m with (a, b) drawn from an explicit MINSTD generator.
 * All arithmetic uses long and masks/floorMod, so results equal the Python version bit for bit.
 *
 * Run: javac HashFunctions.java && java HashFunctions ../data/accounts.csv
 */
public final class HashFunctions {
    public static final long P31 = 2_147_483_647L;
    public static final int W = 32;
    public static final long A_KNUTH = 2_654_435_769L;
    public static final long SEED = 2026;

    private HashFunctions() { }

    /** CLRS division method. */
    public static long division(long k, long m) { return Math.floorMod(k, m); }

    /** CLRS multiply-shift: low w bits of k*a (long multiplication wraps mod 2^64, which keeps the low bits exact). */
    public static long multiplyShift(long k, int ell, long a, int w) {
        if (k < 0) throw new IllegalArgumentException("keys must be non-negative");
        long low = (k * a) & ((1L << w) - 1);
        return low >>> (w - ell);
    }

    public static long multiplyShift(long k, int ell) { return multiplyShift(k, ell, A_KNUTH, W); }

    public static long minstdNext(long x) { return (x * 48271L) % P31; }

    /** One member h_ab of the universal family H_pm. */
    public record Universal(long a, long b, long m, long p) implements LongUnaryOperator {
        public long applyAsLong(long k) {
            if (k < 0 || k >= p) throw new IllegalArgumentException("keys must lie in 0..p-1");
            return Math.floorMod(Math.floorMod(a * k + b, p), m);
        }

        public static Universal fromSeed(long seed, long m, long p) {
            long x = minstdNext(seed);
            long a = 1 + x % (p - 1);
            x = minstdNext(x);
            return new Universal(a, x % p, m, p);
        }
    }

    public static int[] shardLoads(List<Long> keys, LongUnaryOperator h, int m) {
        int[] loads = new int[m];
        for (long k : keys) loads[(int) h.applyAsLong(k)]++;
        return loads;
    }

    public static long collidingPairs(int[] loads) {
        long s = 0;
        for (int c : loads) s += (long) c * (c - 1) / 2;
        return s;
    }

    public record Method(String name, LongUnaryOperator h) { }

    public static List<Method> methods(int m) {
        int ell = Integer.numberOfTrailingZeros(m);
        if (1 << ell != m) throw new IllegalArgumentException("multiply-shift needs m = 2^l");
        Universal u = Universal.fromSeed(SEED, m, P31);
        return List.of(new Method("Division k mod 8", k -> division(k, m)),
                new Method("Multiply-shift", k -> multiplyShift(k, ell)),
                new Method("Universal a=" + u.a() + " b=" + u.b(), u));
    }

    /** Tiny key-value store with one list of (key, value) per bucket. */
    public static final class ShardedStore {
        final LongUnaryOperator h;
        final List<List<long[]>> buckets = new ArrayList<>();
        public ShardedStore(LongUnaryOperator h, int m) { this.h = h; for (int i = 0; i < m; i++) buckets.add(new ArrayList<>()); }
        List<long[]> b(long k) { return buckets.get((int) h.applyAsLong(k)); }
        public void put(long k, long v) {
            for (long[] e : b(k)) if (e[0] == k) { e[1] = v; return; }
            b(k).add(new long[] { k, v });
        }
        public Long get(long k) { for (long[] e : b(k)) if (e[0] == k) return e[1]; return null; }
        public boolean delete(long k) { return b(k).removeIf(e -> e[0] == k); }
        public int size() { int s = 0; for (List<long[]> x : buckets) s += x.size(); return s; }
    }

    static List<Long> load(Path csv) throws IOException {
        List<Long> out = new ArrayList<>();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) if (!line.isBlank()) out.add(Long.parseLong(line.trim()));
        return out;
    }

    public static void main(String[] args) throws IOException {
        List<Long> keys = load(Path.of(args.length > 0 ? args[0] : "../data/accounts.csv"));
        int m = 8;
        for (Method me : methods(m)) {
            int[] loads = shardLoads(keys, me.h(), m);
            StringBuilder sb = new StringBuilder();
            int max = 0;
            for (int c : loads) { sb.append(c).append(' '); max = Math.max(max, c); }
            System.out.println(me.name() + ": loads " + sb.toString().trim() + "  max " + max + "  colliding pairs " + collidingPairs(loads));
        }
        int n = keys.size();
        System.out.println("Keys: " + n + "  Shards: " + m + "  Ideal colliding pairs C(n,2)/m = "
                + String.format(Locale.ROOT, "%.2f", n * (n - 1) / 2 / (double) m));
    }
}
