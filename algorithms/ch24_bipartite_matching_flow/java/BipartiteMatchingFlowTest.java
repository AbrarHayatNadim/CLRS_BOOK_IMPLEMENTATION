import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashSet;
import java.util.List;
import java.util.Random;
import java.util.Set;

/** Dependency-free tests. Run: javac *.java && java BipartiteMatchingFlowTest */
public final class BipartiteMatchingFlowTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    static int brute(int l, int nl, boolean[][] adj, boolean[] used) {
        if (l == nl) return 0;
        int b = brute(l + 1, nl, adj, used);
        for (int r = 0; r < used.length; r++)
            if (adj[l][r] && !used[r]) { used[r] = true; b = Math.max(b, 1 + brute(l + 1, nl, adj, used)); used[r] = false; }
        return b;
    }

    static boolean[][] adjOf(BipartiteMatchingFlow.Instance in) {
        boolean[][] a = new boolean[in.drivers().size()][in.orders().size()];
        for (int[] p : in.pairs()) a[p[0]][p[1]] = true;
        return a;
    }

    public static void main(String[] args) throws Exception {
        check(BipartiteMatchingFlow.maximumMatching(0, 0, List.of()).matching().isEmpty(), "empty");
        check(BipartiteMatchingFlow.maximumMatching(3, 2, List.of()).matching().isEmpty(), "no edges");
        check(BipartiteMatchingFlow.maximumMatching(2, 1, List.of(new int[] { 0, 0 }, new int[] { 1, 0 })).matching().size() == 1, "shared order");
        BipartiteMatchingFlow.Result rr = BipartiteMatchingFlow.maximumMatching(2, 2,
                List.of(new int[] { 0, 0 }, new int[] { 0, 1 }, new int[] { 1, 0 }));
        check(rr.matching().size() == 2 && rr.matching().get(0)[1] == 1, "rerouting");

        Random rng = new Random(5);
        for (int trial = 0; trial < 400; trial++) {
            int nl = rng.nextInt(7), nr = rng.nextInt(7);
            double p = new double[] { 0.2, 0.35, 0.5, 0.8 }[rng.nextInt(4)];
            List<int[]> pairs = new ArrayList<>();
            boolean[][] adj = new boolean[nl][nr];
            for (int l = 0; l < nl; l++) for (int r = 0; r < nr; r++) if (rng.nextDouble() < p) { pairs.add(new int[] { l, r }); adj[l][r] = true; }
            Collections.shuffle(pairs, rng);
            BipartiteMatchingFlow.Result res = BipartiteMatchingFlow.maximumMatching(nl, nr, pairs);
            Set<Integer> ls = new HashSet<>(), rs = new HashSet<>();
            boolean ok = true;
            for (int[] e : res.matching()) ok &= ls.add(e[0]) && rs.add(e[1]) && adj[e[0]][e[1]];
            check(ok, "valid matching " + trial);
            check(res.matching().size() == brute(0, nl, adj, new boolean[nr]), "maximum size " + trial);
            check(res.paths() == res.matching().size(), "one match per augmenting path " + trial);
        }

        BipartiteMatchingFlow.Instance in = BipartiteMatchingFlow.load(Path.of("../data/qualified.csv"));
        BipartiteMatchingFlow.Result d = BipartiteMatchingFlow.maximumMatching(in.drivers().size(), in.orders().size(), in.pairs());
        StringBuilder sb = new StringBuilder();
        for (int[] e : d.matching()) sb.append(in.drivers().get(e[0])).append('-').append(in.orders().get(e[1])).append(' ');
        check(sb.toString().equals("Aiman-O2 Bala-O1 Chen-O4 Devi-O3 "), "drivers matching");
        check(brute(0, 5, adjOf(in), new boolean[5]) == 4, "data maximum is 4");
        check(d.paths() == 4, "four augmenting paths");
        System.out.println("All " + passed + " checks passed.");
    }
}
