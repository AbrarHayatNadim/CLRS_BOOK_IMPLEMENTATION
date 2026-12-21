import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Random;
import java.util.Set;

/** Dependency-free tests. Run: javac *.java && java OnlineCachingTest */
public final class OnlineCachingTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    static int brute(List<String> req, int i, Set<String> cache, int k) {
        if (i == req.size()) return 0;
        String b = req.get(i);
        if (cache.contains(b)) return brute(req, i + 1, cache, k);
        if (cache.size() < k) { Set<String> c = new HashSet<>(cache); c.add(b); return 1 + brute(req, i + 1, c, k); }
        int best = Integer.MAX_VALUE;
        for (String v : cache) { Set<String> c = new HashSet<>(cache); c.remove(v); c.add(b); best = Math.min(best, brute(req, i + 1, c, k)); }
        return 1 + best;
    }

    static List<String> chars(String s) { List<String> out = new ArrayList<>(); for (char c : s.toCharArray()) out.add(String.valueOf(c)); return out; }

    public static void main(String[] args) throws Exception {
        check(OnlineCaching.lru(List.of(), 2).misses() == 0, "empty");
        check(OnlineCaching.randomizedMarking(chars("abcabc"), 3, 1).misses() == 3, "fits");
        check(OnlineCaching.furthestInFuture(chars("aaa"), 1).misses() == 1, "k=1 repeated");
        boolean threw = false;
        try { OnlineCaching.lru(List.of("a"), 0); } catch (IllegalArgumentException e) { threw = true; }
        check(threw, "k = 0 rejected");
        List<String> cyc = new ArrayList<>();
        for (int r = 0; r < 5; r++) cyc.addAll(chars("abcd"));
        check(OnlineCaching.lru(cyc, 3).misses() == 20 && OnlineCaching.furthestInFuture(cyc, 3).misses() == 9, "LRU cycle worst case");
        Random rng = new Random(3);
        for (int t = 0; t < 150; t++) {
            int k = 1 + rng.nextInt(3), n = rng.nextInt(11);
            List<String> req = new ArrayList<>();
            for (int i = 0; i < n; i++) req.add(String.valueOf("abcde".charAt(rng.nextInt(5))));
            check(OnlineCaching.furthestInFuture(req, k).misses() == brute(req, 0, new HashSet<>(), k), "FIF optimal " + req);
        }
        for (int t = 0; t < 120; t++) {
            int k = 1 + rng.nextInt(5), alpha = k + 1 + rng.nextInt(3), n = 1 + rng.nextInt(40);
            List<String> req = new ArrayList<>();
            for (int i = 0; i < n; i++) req.add(String.valueOf("abcdefgh".charAt(rng.nextInt(alpha))));
            int opt = OnlineCaching.furthestInFuture(req, k).misses(), ph = OnlineCaching.kPhases(req, k);
            check(OnlineCaching.lru(req, k).misses() <= k * opt, "LRU k-competitive");
            long total = 0;
            boolean ok = true;
            for (int s = 1; s <= 60; s++) {
                OnlineCaching.Result r = OnlineCaching.randomizedMarking(req, k, s);
                ok &= r.phases() == ph && r.misses() <= k * ph && r.misses() >= opt;
                total += r.misses();
            }
            check(ok, "marking phases and per-phase bound");
            check(total / 60.0 <= OnlineCaching.twoHarmonic(k) * opt + 1e-9, "marking mean <= 2 H_k OPT");
        }
        OnlineCaching.Lcg g = new OnlineCaching.Lcg(1);
        check(g.next() == 908834774L && g.next() == 1093944153L && g.next() == 1392341196L, "LCG values");
        String json = Files.readString(Path.of("../data/cdn_requests.json"));
        List<String> req = OnlineCaching.strings(json, "requests");
        check(OnlineCaching.furthestInFuture(req, 3).misses() == 8, "CDN optimum");
        check(OnlineCaching.lru(req, 3).misses() == 16, "CDN LRU");
        OnlineCaching.Result mk = OnlineCaching.randomizedMarking(req, 3, 2021);
        check(mk.misses() == 12 && mk.phases() == 6, "CDN marking seed 2021");
        System.out.println("All " + passed + " checks passed.");
    }
}
