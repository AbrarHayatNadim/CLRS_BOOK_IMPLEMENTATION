import java.nio.file.Path;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.Random;
import java.util.TreeMap;

/** Dependency-free tests. Run: javac *.java && java DirectAddressTest */
public final class DirectAddressTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    private static boolean throwsIAE(Runnable r) {
        try { r.run(); return false; } catch (IllegalArgumentException e) { return true; }
    }

    public static void main(String[] args) throws Exception {
        DirectAddress.Table one = new DirectAddress.Table(0, 0);
        check(one.search(0) == null, "empty search");
        one.insert(new DirectAddress.Booking(0, "A"));
        check(one.search(0).ref().equals("A"), "single insert");
        one.delete(0);
        check(one.search(0) == null && one.items().isEmpty(), "single delete");

        DirectAddress.Table t = new DirectAddress.Table(1, 12);
        check(throwsIAE(() -> t.search(0)), "below universe");
        check(throwsIAE(() -> t.insert(new DirectAddress.Booking(13, "X"))), "above universe");
        check(throwsIAE(() -> new DirectAddress.Table(5, 4)), "empty universe");
        t.delete(3);
        check(t.items().isEmpty(), "delete missing is a no-op");
        t.insert(new DirectAddress.Booking(2, "old")); t.insert(new DirectAddress.Booking(2, "new"));
        check(t.search(2).ref().equals("new") && t.items().size() == 1, "insert overwrites");

        Random rng = new Random(23);
        for (int trial = 0; trial < 40; trial++) {
            int lo = rng.nextInt(11) - 5, hi = lo + rng.nextInt(31);
            DirectAddress.Table d = new DirectAddress.Table(lo, hi);
            Map<Integer, String> ref = new HashMap<>();
            boolean ok = true;
            for (int i = 0; i < 200; i++) {
                int k = lo + rng.nextInt(hi - lo + 1);
                double r = rng.nextDouble();
                if (r < 0.45) { String v = "v" + rng.nextInt(1000); d.insert(new DirectAddress.Booking(k, v)); ref.put(k, v); }
                else if (r < 0.7) { d.delete(k); ref.remove(k); }
                else { DirectAddress.Booking g = d.search(k); ok &= Objects.equals(g == null ? null : g.ref(), ref.get(k)); }
            }
            Map<Integer, String> got = new TreeMap<>();
            for (DirectAddress.Booking b : d.items()) got.put(b.seat(), b.ref());
            check(ok && got.equals(new TreeMap<>(ref)), "random vs HashMap trial " + trial);
        }

        DirectAddress.Table big = new DirectAddress.Table(0, 999);
        for (int k = 0; k < 1000; k += 7) big.insert(new DirectAddress.Booking(k, "x"));
        long before = big.accesses; big.search(994); big.search(3);
        check(big.accesses - before == 2, "one slot per operation");

        List<DirectAddress.Op> ops = DirectAddress.load(Path.of("../data/bookings.csv"));
        DirectAddress.Table bus = new DirectAddress.Table(1, 12);
        DirectAddress.Summary s = DirectAddress.run(ops, bus);
        StringBuilder sb = new StringBuilder();
        for (DirectAddress.Booking b : bus.items()) sb.append(b.seat()).append('=').append(b.ref()).append(' ');
        check(sb.toString().trim().equals("1=BK104 3=BK106 7=BK101 8=BK107 12=BK103"), "bookings final seats");
        check(s.booked == 6 && s.rejected == 1 && s.cancelled == 1 && s.cancelEmpty == 1 && s.hits == 1 && s.misses == 1, "bookings counts");
        check(bus.accesses == 18, "bookings accesses");
        System.out.println("All " + passed + " checks passed.");
    }
}
