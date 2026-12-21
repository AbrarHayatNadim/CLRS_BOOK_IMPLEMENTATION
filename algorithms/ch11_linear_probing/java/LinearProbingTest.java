import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.Random;
import java.util.Set;

/** Dependency-free tests. Run: javac *.java && java LinearProbingTest */
public final class LinearProbingTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    static boolean invariant(LinearProbing.Table t, int m) {
        for (int q = 0; q < m; q++) {
            LinearProbing.Entry e = t.slot(q);
            if (e == null) continue;
            for (int p = t.h1(e.key()); p != q; p = (p + 1) % m) if (t.slot(p) == null) return false;
        }
        return true;
    }

    public static void main(String[] args) throws Exception {
        LinearProbing.Table g = new LinearProbing.Table(11);
        check(g.g(880412, 7) == 2 && g.g(880571, 0) == 1 && g.g(880571, 10) == 0, "g(k, q)");

        LinearProbing.Table one = new LinearProbing.Table(1);
        check(one.search(5) < 0 && !one.delete(5), "empty, delete missing");
        one.insert(5, "a");
        check(Objects.equals(one.get(5), "a"), "single");
        try { one.insert(6, "b"); check(false, "overflow"); } catch (LinearProbing.TableOverflow e) { check(true, "overflow"); }
        check(one.delete(5) && one.size() == 0, "single delete");

        LinearProbing.Table full = new LinearProbing.Table(7);
        long[] keys = { 3, 10, 17, 4, 0, 7, 6 };
        for (long k : keys) full.insert(k, k);
        check(full.loadFactor() == 1.0 && full.search(99) < 0, "full table");
        full.delete(10);
        boolean ok = invariant(full, 7) && full.size() == 6;
        for (long k : keys) if (k != 10) ok &= Objects.equals(full.get(k), k);
        check(ok, "delete inside a full table");

        Random rng = new Random(27);
        for (int m : new int[] { 1, 2, 5, 11, 31 }) {
            LinearProbing.Table t = new LinearProbing.Table(m);
            Map<Long, Integer> ref = new HashMap<>();
            boolean good = true;
            for (int i = 0; i < 1500; i++) {
                long k = rng.nextInt(3 * m + 1);
                double r = rng.nextDouble();
                if (r < 0.45 && (ref.containsKey(k) || ref.size() < m)) { int v = rng.nextInt(100); t.put(k, v); ref.put(k, v); }
                else if (r < 0.75) good &= t.delete(k) == (ref.remove(k) != null);
                else good &= Objects.equals(t.get(k), ref.get(k));
                good &= t.size() == ref.size() && invariant(t, m);
            }
            for (Map.Entry<Long, Integer> e : ref.entrySet()) good &= Objects.equals(t.get(e.getKey()), e.getValue());
            check(good, "random vs HashMap m=" + m);
        }

        LinearProbing.Table churn = new LinearProbing.Table(101);
        Set<Long> live = new HashSet<>();
        for (int i = 0; i < 5000; i++) {
            long k = rng.nextInt(1_000_001);
            if (live.size() < 50 && !live.contains(k)) { churn.insert(k, 0); live.add(k); }
            else if (!live.isEmpty()) { List<Long> l = new ArrayList<>(live); long x = l.get(rng.nextInt(l.size())); churn.delete(x); live.remove(x); }
        }
        int occupied = 0;
        for (int q = 0; q < 101; q++) if (churn.slot(q) != null) occupied++;
        boolean found = true;
        for (long k : live) found &= churn.search(k) >= 0;
        check(occupied == live.size() && invariant(churn, 101) && found, "no tombstones after churn");

        List<LinearProbing.Op> ops = LinearProbing.load(Path.of("../data/payments.csv"));
        LinearProbing.Table t = new LinearProbing.Table(11);
        String res = String.join(" ", LinearProbing.run(ops, t));
        check(res.equals("+880102@3(1) +880190@4(2) +880257@5(2) +880336@6(1) +880412@7(3) +880494@10(1) "
                + "+880571@0(2) +880649@1(2) -880190:ok(2) -880571:ok(2) ?880412:5(1) "
                + "?880190:miss(5) ?880649:0(1) -880723:missing(1)"), "payments requests");
        long[] want = { 880649, -1, -1, 880102, 880257, 880412, 880336, -1, -1, -1, 880494 };
        boolean same = true;
        for (int q = 0; q < 11; q++) same &= want[q] < 0 ? t.slot(q) == null : t.slot(q) != null && t.slot(q).key() == want[q];
        check(same, "payments final table");
        check(t.size() == 6 && t.probes == 26 && t.moves == 3, "payments counts");
        System.out.println("All " + passed + " checks passed.");
    }
}
