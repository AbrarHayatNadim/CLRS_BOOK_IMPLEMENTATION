import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java OptimalBSTTest */
public final class OptimalBSTTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    /** Every BST on keys k_i..k_j with dummy leaves. */
    static List<OptimalBST.Node> allBsts(int i, int j) {
        List<OptimalBST.Node> out = new ArrayList<>();
        if (j < i) { out.add(new OptimalBST.Node(0, j, null, null)); return out; }
        for (int r = i; r <= j; r++)
            for (OptimalBST.Node l : allBsts(i, r - 1))
                for (OptimalBST.Node rt : allBsts(r + 1, j)) out.add(new OptimalBST.Node(r, -1, l, rt));
        return out;
    }

    static void inorder(OptimalBST.Node t, List<Integer> out) {
        if (t.isDummy()) return;
        inorder(t.left(), out); out.add(t.r()); inorder(t.right(), out);
    }

    public static void main(String[] args) throws Exception {
        check(OptimalBST.optimalBst(new int[0], new int[] { 7 }, null).e()[1][0] == 7, "no keys");
        check(OptimalBST.optimalBst(new int[] { 5 }, new int[] { 2, 3 }, null).e()[1][1] == 15, "one key");
        OptimalBST.Tables clrs = OptimalBST.optimalBst(new int[] { 15, 10, 5, 10, 20 }, new int[] { 5, 10, 5, 5, 5, 10 }, null);
        check(clrs.e()[1][5] == 275 && clrs.root()[1][5] == 2, "CLRS figure");
        int[] catalan = { 1, 1, 2, 5, 14, 42, 132 };
        for (int n = 0; n <= 6; n++) check(allBsts(1, n).size() == catalan[n], "catalan n=" + n);
        Random rng = new Random(14);
        for (int t = 0; t < 120; t++) {
            int n = 1 + rng.nextInt(7);
            int[] p = new int[n], q = new int[n + 1];
            for (int i = 0; i < n; i++) p[i] = rng.nextInt(21);
            for (int i = 0; i <= n; i++) q[i] = rng.nextInt(21);
            OptimalBST.Tables tb = OptimalBST.optimalBst(p, q, null);
            long best = Long.MAX_VALUE;
            for (OptimalBST.Node cand : allBsts(1, n)) best = Math.min(best, OptimalBST.treeCost(cand, p, q, 0));
            OptimalBST.Node tree = OptimalBST.construct(tb.root(), 1, n);
            List<Integer> keys = new ArrayList<>();
            inorder(tree, keys);
            check(tb.e()[1][n] == best, "optimal t=" + t);
            check(OptimalBST.treeCost(tree, p, q, 0) == best && keys.size() == n, "constructed tree t=" + t);
        }
        for (int n = 1; n <= 8; n++) {
            int[] p = new int[n], q = new int[n + 1];
            java.util.Arrays.fill(p, 1); java.util.Arrays.fill(q, 1);
            OptimalBST.Counter c = new OptimalBST.Counter();
            OptimalBST.optimalBst(p, q, c);
            check(c.checks == (long) n * (n + 1) * (n + 2) / 6, "checks n=" + n);
        }
        OptimalBST.Lookups d = OptimalBST.load(Path.of("../data/spellcheck_lookups.csv"));
        OptimalBST.Counter c = new OptimalBST.Counter();
        OptimalBST.Tables tb = OptimalBST.optimalBst(d.p(), d.q(), c);
        check(tb.e()[1][5] == 253 && tb.w()[1][5] == 100 && c.checks == 35, "spellcheck cost");
        check(OptimalBST.show(OptimalBST.construct(tb.root(), 1, 5), d.words()).equals("card(bank, loan(fee, rate))"), "spellcheck tree");
        check(OptimalBST.treeCost(OptimalBST.middleTree(1, 5), d.p(), d.q(), 0) == 284, "middle tree");
        check(OptimalBST.perLookup(253, 100).equals("2.53") && OptimalBST.perLookup(1, 3).equals("0.33"), "format");
        System.out.println("All " + passed + " checks passed.");
    }
}
