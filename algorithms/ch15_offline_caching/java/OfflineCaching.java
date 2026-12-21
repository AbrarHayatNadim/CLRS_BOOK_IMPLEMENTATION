import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

/**
 * Offline caching (CLRS 4th ed., Section 15.4): the best possible hit rate of a
 * bank API's FX-rate cache, from a recorded request trace, versus LRU.
 * FURTHEST-IN-FUTURE evicts the block whose next request is furthest away
 * (never again = infinitely far); ties go to the lowest slot. The cache starts empty.
 *
 * Run: javac OfflineCaching.java && java OfflineCaching ../data/fx_requests.csv
 */
public final class OfflineCaching {
    public static final int CACHE_SLOTS = 3;
    static final int INF = Integer.MAX_VALUE;

    /** misses, hits and the block evicted at each request (null if none). */
    public record Result(int misses, int hits, List<String> evicted) { }

    /** Picks the slot to evict at request i. */
    interface Policy { int choose(int i, String[] slots); void seen(int i, boolean hit); }

    private OfflineCaching() { }

    /** nxt[i] = index of the next request for req[i] after i, or INF. One backward pass. */
    public static int[] nextUse(List<String> req) {
        int[] nxt = new int[req.size()];
        Map<String, Integer> last = new HashMap<>();
        for (int i = req.size() - 1; i >= 0; i--) {
            nxt[i] = last.getOrDefault(req.get(i), INF);
            last.put(req.get(i), i);
        }
        return nxt;
    }

    static Result simulate(List<String> req, int k, Policy p) {
        if (k < 1) throw new IllegalArgumentException("cache size must be at least 1");
        String[] slots = new String[k];
        int misses = 0, hits = 0;
        List<String> evicted = new ArrayList<>();
        for (int i = 0; i < req.size(); i++) {
            String b = req.get(i);
            int j = indexOf(slots, b);
            if (j >= 0) { hits++; evicted.add(null); p.seen(i, true); continue; }   // cache hit
            misses++;
            j = indexOf(slots, null);
            String victim = null;
            if (j < 0) { j = p.choose(i, slots); victim = slots[j]; }             // full: evict
            evicted.add(victim);
            slots[j] = b;
            p.seen(i, false);
        }
        return new Result(misses, hits, evicted);
    }

    static int indexOf(String[] a, String x) {
        for (int j = 0; j < a.length; j++) if (x == null ? a[j] == null : x.equals(a[j])) return j;
        return -1;
    }

    /** CLRS 15.4: evict the block whose next request is furthest in the future. */
    public static Result furthestInFuture(List<String> req, int k) {
        int[] nxt = nextUse(req);
        Map<String, Integer> nextReq = new HashMap<>();
        return simulate(req, k, new Policy() {
            public int choose(int i, String[] slots) {
                long best = -1; int bestJ = -1;
                for (int j = 0; j < slots.length; j++) {
                    long t = nextReq.getOrDefault(slots[j], INF);
                    if (t > best) { best = t; bestJ = j; }      // strict: ties keep the lowest slot
                }
                return bestJ;
            }
            public void seen(int i, boolean hit) { nextReq.put(req.get(i), nxt[i]); }
        });
    }

    /** Least recently used (online). */
    public static Result lru(List<String> req, int k) {
        Map<String, Integer> last = new HashMap<>();
        return simulate(req, k, new Policy() {
            public int choose(int i, String[] slots) {
                int bestJ = 0;
                for (int j = 1; j < slots.length; j++) if (last.get(slots[j]) < last.get(slots[bestJ])) bestJ = j;
                return bestJ;
            }
            public void seen(int i, boolean hit) { last.put(req.get(i), i); }
        });
    }

    static List<String> load(Path csv) throws IOException {
        List<String> out = new ArrayList<>();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            out.add(line.split(",")[1].trim());
        }
        return out;
    }

    public static void main(String[] args) throws IOException {
        List<String> req = load(Path.of(args.length > 0 ? args[0] : "../data/fx_requests.csv"));
        int n = req.size();
        Result[] rs = { furthestInFuture(req, CACHE_SLOTS), lru(req, CACHE_SLOTS) };
        String[] names = { "Furthest-in-future", "LRU" };
        for (int t = 0; t < 2; t++)
            System.out.println(String.format(Locale.ROOT, "%s: misses %d, hits %d of %d requests (hit rate %.1f%%)",
                    names[t], rs[t].misses(), rs[t].hits(), n, 100.0 * rs[t].hits() / n));
    }
}
