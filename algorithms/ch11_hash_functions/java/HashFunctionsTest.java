import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java HashFunctionsTest */
public final class HashFunctionsTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    public static void main(String[] args) throws Exception {
        // the same known values as the Python tests: bit-for-bit agreement
        check(HashFunctions.division(7301024, 8) == 0, "division");
        check(HashFunctions.multiplyShift(7301024, 3) == 7, "multiply-shift account");
        check(HashFunctions.multiplyShift(123456789, 10) == 747, "multiply-shift 123456789");
        check(HashFunctions.multiplyShift(9_000_000_000_000_000_000L, 14) == 1369, "multiply-shift with overflowing product");
        check(HashFunctions.minstdNext(1) == 48271 && HashFunctions.minstdNext(2026) == 97797046, "minstd");
        HashFunctions.Universal u = HashFunctions.Universal.fromSeed(2026, 8, HashFunctions.P31);
        check(u.a() == 97797047 && u.b() == 592151360, "universal draw");
        check(u.applyAsLong(7301024) == 3 && u.applyAsLong(0) == 0 && u.applyAsLong(HashFunctions.P31 - 1) == 1, "universal values");

        Random rng = new Random(25);
        HashFunctions.Universal u16 = HashFunctions.Universal.fromSeed(5, 16, HashFunctions.P31);
        boolean inRange = true;
        for (int i = 0; i < 2000; i++) {
            long k = (long) (rng.nextDouble() * HashFunctions.P31);
            long d = HashFunctions.division(k, 13), ms = HashFunctions.multiplyShift(k, 4), uu = u16.applyAsLong(k);
            inRange &= d >= 0 && d < 13 && ms >= 0 && ms < 16 && uu >= 0 && uu < 16;
        }
        check(inRange, "ranges");
        try { HashFunctions.multiplyShift(-1, 3); check(false, "negative key"); } catch (IllegalArgumentException e) { check(true, "negative key"); }
        try { u16.applyAsLong(HashFunctions.P31); check(false, "key >= p"); } catch (IllegalArgumentException e) { check(true, "key >= p"); }

        long p = 13, m = 4, size = (p - 1) * p;
        boolean universal = true;
        for (long k = 0; k < p; k++)
            for (long l = k + 1; l < p; l++) {
                int bad = 0;
                for (long a = 1; a < p; a++)
                    for (long b = 0; b < p; b++) {
                        HashFunctions.Universal h = new HashFunctions.Universal(a, b, m, p);
                        if (h.applyAsLong(k) == h.applyAsLong(l)) bad++;
                    }
                universal &= bad <= size / (double) m;
            }
        check(universal, "H_pm is universal (exhaustive, p=13, m=4)");

        List<Long> mult16 = new ArrayList<>();
        for (int i = 1; i < 40; i++) mult16.add(16L * i);
        check(HashFunctions.shardLoads(mult16, k -> HashFunctions.division(k, 8), 8)[0] == 39, "k mod 8 on multiples of 16");
        check(Arrays.stream(HashFunctions.shardLoads(mult16, k -> HashFunctions.division(k, 7), 7)).max().getAsInt() < 10, "prime m spreads them");
        check(HashFunctions.collidingPairs(new int[] { 12, 0 }) == 66 && HashFunctions.collidingPairs(new int[] { 3, 2 }) == 4
                && HashFunctions.collidingPairs(new int[0]) == 0, "colliding pairs");

        Random r2 = new Random(250);
        for (HashFunctions.Method me : HashFunctions.methods(8)) {
            HashFunctions.ShardedStore st = new HashFunctions.ShardedStore(me.h(), 8);
            Map<Long, Long> ref = new HashMap<>();
            boolean ok = !st.delete(42);
            for (int i = 0; i < 800; i++) {
                long k = 16L * r2.nextInt(62500);
                double r = r2.nextDouble();
                if (r < 0.45) { long v = r2.nextInt(100); st.put(k, v); ref.put(k, v); }
                else if (r < 0.7) ok &= st.delete(k) == (ref.remove(k) != null);
                else ok &= Objects.equals(st.get(k), ref.get(k));
            }
            ok &= st.size() == ref.size();
            for (Map.Entry<Long, Long> e : ref.entrySet()) ok &= Objects.equals(st.get(e.getKey()), e.getValue());
            check(ok, "store vs HashMap: " + me.name());
        }

        List<Long> keys = HashFunctions.load(Path.of("../data/accounts.csv"));
        int[][] want = { { 12, 0, 0, 0, 0, 0, 0, 0 }, { 1, 3, 0, 2, 1, 1, 3, 1 }, { 0, 3, 1, 3, 1, 0, 4, 0 } };
        long[] pairs = { 66, 7, 12 };
        List<HashFunctions.Method> ms = HashFunctions.methods(8);
        for (int i = 0; i < 3; i++) {
            int[] got = HashFunctions.shardLoads(keys, ms.get(i).h(), 8);
            check(Arrays.equals(got, want[i]) && HashFunctions.collidingPairs(got) == pairs[i], "accounts " + ms.get(i).name());
        }
        System.out.println("All " + passed + " checks passed.");
    }
}
