import java.io.IOException;
import java.math.BigDecimal;
import java.math.RoundingMode;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * Online caching (CLRS 4th ed., Section 27.3): LRU (k-competitive) and RANDOMIZED-MARKING (expected misses
 * <= 2 H_k * OPT) against the offline optimum FURTHEST-IN-FUTURE, for a CDN edge cache of a bank's mobile web app.
 * Slots: a new block takes the evicted block's slot or the first empty slot. Randomness: the documented LCG
 * x = 6364136223846793005 x + 1442695040888963407 (mod 2^64), draw = x >>> 33, choice = draw % (#unmarked slots).
 *
 * Run: javac OnlineCaching.java && java OnlineCaching ../data/cdn_requests.json
 */
public final class OnlineCaching {
    public record Result(int misses, int phases, List<String> outcome) { }

    private OnlineCaching() { }

    public static final class Lcg {
        private long x;
        public Lcg(long seed) { x = seed; }
        public long next() { x = 6364136223846793005L * x + 1442695040888963407L; return x >>> 33; }
    }

    static void check(int k) { if (k < 1) throw new IllegalArgumentException("cache size must be at least 1"); }

    static int indexOf(String[] slots, String b) {
        for (int j = 0; j < slots.length; j++) if (java.util.Objects.equals(b, slots[j])) return j;
        return -1;
    }

    public static Result lru(List<String> req, int k) {
        check(k);
        String[] slots = new String[k];
        Map<String, Integer> last = new HashMap<>();
        int misses = 0;
        List<String> out = new ArrayList<>();
        for (int i = 0; i < req.size(); i++) {
            String b = req.get(i);
            int j = indexOf(slots, b);
            if (j >= 0) out.add("hit");
            else {
                misses++; out.add("miss");
                j = indexOf(slots, null);
                if (j < 0) {                                           // evict the least recently used block
                    j = 0;
                    for (int s = 1; s < k; s++) if (last.get(slots[s]) < last.get(slots[j])) j = s;
                }
                slots[j] = b;
            }
            last.put(b, i);
        }
        return new Result(misses, 0, out);
    }

    public static Result randomizedMarking(List<String> req, int k, long seed) {
        check(k);
        Lcg rng = new Lcg(seed);
        String[] slots = new String[k];
        boolean[] marked = new boolean[k];
        int misses = 0, phases = req.isEmpty() ? 0 : 1;
        List<String> out = new ArrayList<>();
        for (String b : req) {
            int j = indexOf(slots, b);
            if (j >= 0) out.add("hit");
            else {
                misses++; out.add("miss");
                j = indexOf(slots, null);
                if (j < 0) {
                    boolean all = true;
                    for (boolean m : marked) all &= m;
                    if (all) { Arrays.fill(marked, false); phases++; }  // new phase
                    List<Integer> unmarked = new ArrayList<>();
                    for (int s = 0; s < k; s++) if (!marked[s]) unmarked.add(s);
                    j = unmarked.get((int) (rng.next() % unmarked.size()));
                }
                slots[j] = b;
            }
            marked[j] = true;
        }
        return new Result(misses, phases, out);
    }

    public static Result furthestInFuture(List<String> req, int k) {
        check(k);
        int n = req.size();
        int[] nxt = new int[n];
        Map<String, Integer> seen = new HashMap<>();
        for (int i = n - 1; i >= 0; i--) { nxt[i] = seen.getOrDefault(req.get(i), n + 1); seen.put(req.get(i), i); }
        String[] slots = new String[k];
        Map<String, Integer> nextUse = new HashMap<>();
        int misses = 0;
        List<String> out = new ArrayList<>();
        for (int i = 0; i < n; i++) {
            String b = req.get(i);
            int j = indexOf(slots, b);
            if (j >= 0) out.add("hit");
            else {
                misses++; out.add("miss");
                j = indexOf(slots, null);
                if (j < 0) {
                    j = 0;
                    for (int s = 1; s < k; s++) if (nextUse.get(slots[s]) > nextUse.get(slots[j])) j = s;
                }
                slots[j] = b;
            }
            nextUse.put(b, nxt[i]);
        }
        return new Result(misses, 0, out);
    }

    public static int kPhases(List<String> req, int k) {
        int phases = 0;
        Set<String> distinct = new HashSet<>();
        for (String b : req) {
            if (!distinct.contains(b) && distinct.size() == k) distinct.clear();
            if (distinct.isEmpty()) phases++;
            distinct.add(b);
        }
        return phases;
    }

    /** 2 H_k as a double (only used for printing). */
    public static double twoHarmonic(int k) {
        long num = 0, den = 1;
        for (int i = 1; i <= k; i++) { num = num * i + den; den *= i; long g = gcd(num, den); num /= g; den /= g; }
        return 2.0 * num / den;
    }

    static long gcd(long a, long b) { while (b != 0) { long t = a % b; a = b; b = t; } return a; }

    static String fmt(double x, int d) { return new BigDecimal(x).setScale(d, RoundingMode.HALF_EVEN).toPlainString(); }

    static int intField(String json, String key) {
        Matcher m = Pattern.compile("\"" + key + "\"\\s*:\\s*(\\d+)").matcher(json);
        if (!m.find()) throw new IllegalArgumentException("missing " + key);
        return Integer.parseInt(m.group(1));
    }

    static List<String> strings(String json, String key) {
        int i = json.indexOf("\"" + key + "\"");
        int a = json.indexOf('[', i), b = json.indexOf(']', a);
        List<String> out = new ArrayList<>();
        Matcher m = Pattern.compile("\"([^\"]*)\"").matcher(json.substring(a, b));
        while (m.find()) out.add(m.group(1));
        return out;
    }

    public static void main(String[] args) throws IOException {
        String json = Files.readString(Path.of(args.length > 0 ? args[0] : "../data/cdn_requests.json"));
        List<String> req = strings(json, "requests");
        int k = intField(json, "cache_size"), seed = intField(json, "seed"), trials = intField(json, "trials");
        int opt = furthestInFuture(req, k).misses(), lr = lru(req, k).misses();
        Result mk = randomizedMarking(req, k, seed);
        long total = 0;
        for (int s = 1; s <= trials; s++) total += randomizedMarking(req, k, s).misses();
        double mean = (double) total / trials;
        System.out.println(req.size() + " requests, cache of " + k + " pages, " + kPhases(req, k) + " phases");
        System.out.println("Furthest-in-future (offline optimum): " + opt + " misses");
        System.out.println("LRU: " + lr + " misses, ratio " + fmt((double) lr / opt, 3) + " (guarantee k = " + k + ")");
        System.out.println("RANDOMIZED-MARKING, seed " + seed + ": " + mk.misses() + " misses in " + mk.phases() + " phases, ratio "
                + fmt((double) mk.misses() / opt, 3));
        System.out.println("RANDOMIZED-MARKING, mean over seeds 1.." + trials + ": " + fmt(mean, 3) + " misses, ratio "
                + fmt(mean / opt, 3) + " (guarantee 2H_k = " + fmt(twoHarmonic(k), 3) + ")");
    }
}
