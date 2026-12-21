import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java LruListTest */
public final class LruListTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    static boolean invariants(LruList.DList l) {
        int n = 0;
        LruList.Node x = l.nil;
        do {
            if (x.next.prev != x || x.prev.next != x) return false;
            x = x.next;
            if (x != l.nil) n++;
        } while (x != l.nil && n <= 1_000_000);
        List<String> back = l.keysBackward();
        Collections.reverse(back);
        return n == l.size && back.equals(l.keys());
    }

    public static void main(String[] args) throws Exception {
        LruList.DList l = new LruList.DList();
        check(l.listSearch("x") == null && l.nil.next == l.nil && l.nil.prev == l.nil, "empty list");
        try { l.listDelete(l.nil); check(false, "delete nil"); } catch (IllegalArgumentException e) { check(true, "delete nil"); }
        LruList.Node a = new LruList.Node("a", 0), b = new LruList.Node("b", 0), c = new LruList.Node("c", 0);
        l.listPrepend(a); l.listPrepend(c); l.listInsert(b, c);
        check(l.keys().equals(List.of("c", "b", "a")) && invariants(l), "prepend and insert");
        l.listDelete(b);
        check(l.keys().equals(List.of("c", "a")) && invariants(l), "delete middle");
        l.listDelete(a); l.listDelete(c);
        check(l.keys().isEmpty() && invariants(l), "delete to empty");

        Random rng = new Random(2);
        for (int cap : new int[] { 1, 2, 4 }) {
            LruList.LRUCache cache = new LruList.LRUCache(cap);
            LinkedHashMap<String, Double> ref = new LinkedHashMap<>(16, 0.75f, true);   // access order
            boolean ok = true;
            for (int k = 0; k < 500; k++) {
                String key = "k" + rng.nextInt(7);
                cache.get(key, 1.0);
                if (ref.containsKey(key)) ref.get(key);
                else { if (ref.size() == cap) ref.remove(ref.keySet().iterator().next()); ref.put(key, 1.0); }
                List<String> want = new ArrayList<>(ref.keySet());
                Collections.reverse(want);
                ok &= cache.list.keys().equals(want);
            }
            check(ok && invariants(cache.list), "LRU vs LinkedHashMap cap=" + cap);
        }

        LruList.LRUCache q = LruList.replay(LruList.load(Path.of("../data/quote_requests.csv")), LruList.CAPACITY);
        check(q.hits == 4 && q.misses == 6, "hits and misses");
        check(q.evicted.equals(List.of("SGD/MYR", "USD/MYR")), "evictions");
        check(q.list.keys().equals(List.of("EUR/MYR", "BDT/MYR", "SGD/MYR", "GBP/MYR")), "final order");
        check(q.list.probes == 27, "probes");
        System.out.println("All " + passed + " checks passed.");
    }
}
