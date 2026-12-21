import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.TreeSet;

/** Dependency-free tests. Run: javac *.java && java OfflineCachingTest */
public final class OfflineCachingTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    /** Brute force: try every eviction at every miss; memoised on (position, cache contents). */
    static int optimal(List<String> req, int k, int i, TreeSet<String> cache, Map<String, Integer> memo) {
        if (i == req.size()) return 0;
        String key = i + "|" + cache;
        Integer hit = memo.get(key); if (hit != null) return hit;
        String b = req.get(i);
        int best;
        if (cache.contains(b)) best = optimal(req, k, i + 1, cache, memo);
        else if (cache.size() < k) { TreeSet<String> c = new TreeSet<>(cache); c.add(b); best = 1 + optimal(req, k, i + 1, c, memo); }
        else {
            best = Integer.MAX_VALUE;
            for (String v : cache) { TreeSet<String> c = new TreeSet<>(cache); c.remove(v); c.add(b); best = Math.min(best, 1 + optimal(req, k, i + 1, c, memo)); }
        }
        memo.put(key, best);
        return best;
    }

    static List<String> chars(String s) { List<String> out = new ArrayList<>(); for (char c : s.toCharArray()) out.add("" + c); return out; }

    public static void main(String[] args) throws Exception {
        check(OfflineCaching.furthestInFuture(List.of(), 2).misses() == 0, "empty");
        OfflineCaching.Result one = OfflineCaching.furthestInFuture(chars("aaa"), 1);
        check(one.misses() == 1 && one.hits() == 2, "single block");
        check(OfflineCaching.furthestInFuture(chars("abcdab"), 3).evicted().get(3).equals("c"), "never-again block evicted");
        check(OfflineCaching.lru(chars("abcdabcdabcdabcd"), 3).misses() == 16, "LRU cyclic worst case");
        Random rng = new Random(154);
        for (int t = 0; t < 300; t++) {
            int k = 1 + rng.nextInt(3), alpha = 1 + rng.nextInt(5), n = rng.nextInt(13);
            List<String> req = new ArrayList<>();
            for (int i = 0; i < n; i++) req.add("" + (char) ('a' + rng.nextInt(alpha)));
            int f = OfflineCaching.furthestInFuture(req, k).misses();
            check(f == optimal(req, k, 0, new TreeSet<>(), new HashMap<>()), "optimal vs brute force " + t);
            check(f <= OfflineCaching.lru(req, k).misses(), "never worse than LRU " + t);
        }
        List<String> req = OfflineCaching.load(Path.of("../data/fx_requests.csv"));
        OfflineCaching.Result f = OfflineCaching.furthestInFuture(req, OfflineCaching.CACHE_SLOTS);
        OfflineCaching.Result l = OfflineCaching.lru(req, OfflineCaching.CACHE_SLOTS);
        check(f.misses() == 7 && f.hits() == 7, "fx trace Belady");
        check(l.misses() == 13 && l.hits() == 1, "fx trace LRU");
        check(f.evicted().stream().filter(x -> x != null).toList().equals(List.of("USD", "EUR", "SGD", "JPY")), "fx evictions");
        System.out.println("All " + passed + " checks passed.");
    }
}
