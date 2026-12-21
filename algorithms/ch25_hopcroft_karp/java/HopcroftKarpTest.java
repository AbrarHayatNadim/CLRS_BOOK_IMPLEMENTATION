import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashSet;
import java.util.List;
import java.util.Random;
import java.util.Set;

/** Dependency-free tests. Run: javac *.java && java HopcroftKarpTest */
public final class HopcroftKarpTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    static int brute(int l, int nl, boolean[][] adj, boolean[] used) {
        if (l == nl) return 0;
        int b = brute(l + 1, nl, adj, used);
        for (int r = 0; r < used.length; r++)
            if (adj[l][r] && !used[r]) { used[r] = true; b = Math.max(b, 1 + brute(l + 1, nl, adj, used)); used[r] = false; }
        return b;
    }

    static void checkResult(HopcroftKarp.Result res, boolean[][] adj, String name) {
        Set<Integer> ls = new HashSet<>(), rs = new HashSet<>();
        boolean ok = true;
        for (int[] e : res.matching()) ok &= ls.add(e[0]) && rs.add(e[1]) && adj[e[0]][e[1]];
        check(ok, "valid matching " + name);
        int prev = -1, total = 0;
        boolean incr = true, disjoint = true;
        for (List<int[]> ph : res.phases()) {
            int len = ph.get(0).length - 1;
            incr &= len > prev;
            prev = len;
            Set<String> seen = new HashSet<>();
            for (int[] p : ph) {
                disjoint &= p.length - 1 == len;
                for (int i = 0; i < p.length; i++) disjoint &= seen.add((i % 2 == 0 ? "L" : "R") + p[i]);
            }
            total += ph.size();
        }
        check(incr, "path length strictly increases " + name);
        check(disjoint, "paths in a phase are vertex-disjoint and equally short " + name);
        check(total == res.matching().size(), "one edge per path " + name);
    }

    public static void main(String[] args) throws Exception {
        check(HopcroftKarp.hopcroftKarp(0, 0, List.of()).matching().isEmpty(), "empty");
        check(HopcroftKarp.hopcroftKarp(2, 2, List.of()).matching().isEmpty(), "no edges");
        check(HopcroftKarp.hopcroftKarp(3, 1, List.of(new int[] { 0, 0 }, new int[] { 1, 0 }, new int[] { 2, 0 })).matching().size() == 1, "star");

        Random rng = new Random(3);
        for (int trial = 0; trial < 400; trial++) {
            int nl = rng.nextInt(8), nr = rng.nextInt(8);
            double p = new double[] { 0.15, 0.3, 0.5, 0.8 }[rng.nextInt(4)];
            List<int[]> pairs = new ArrayList<>();
            boolean[][] adj = new boolean[nl][nr];
            for (int l = 0; l < nl; l++) for (int r = 0; r < nr; r++) if (rng.nextDouble() < p) { pairs.add(new int[] { l, r }); adj[l][r] = true; }
            Collections.shuffle(pairs, rng);
            HopcroftKarp.Result res = HopcroftKarp.hopcroftKarp(nl, nr, pairs);
            checkResult(res, adj, "trial " + trial);
            check(res.matching().size() == brute(0, nl, adj, new boolean[nr]), "maximum size " + trial);
            check(res.phases().size() <= 2 * (int) Math.sqrt(nl + nr) + 2, "O(sqrt V) phases " + trial);
        }

        HopcroftKarp.Instance in = HopcroftKarp.load(Path.of("../data/applications.csv"));
        HopcroftKarp.Result res = HopcroftKarp.hopcroftKarp(in.students().size(), in.projects().size(), in.pairs());
        StringBuilder sb = new StringBuilder();
        for (int[] e : res.matching()) sb.append(in.students().get(e[0])).append('-').append(in.projects().get(e[1])).append(' ');
        check(sb.toString().equals("Aisyah-P2 Boon-P4 Chandra-P3 Daniel-P6 Farah-P1 Hafiz-P5 "), "applications matching");
        check(res.phases().size() == 3 && res.phases().get(0).size() == 3 && res.phases().get(1).size() == 2
                && res.phases().get(2).size() == 1, "phases of 3, 2, 1 paths");
        check(res.phases().get(2).get(0).length - 1 == 5, "last path has length 5");
        System.out.println("All " + passed + " checks passed.");
    }
}
