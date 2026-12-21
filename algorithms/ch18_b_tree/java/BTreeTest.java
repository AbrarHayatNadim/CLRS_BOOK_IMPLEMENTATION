import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashSet;
import java.util.List;
import java.util.Random;
import java.util.Set;

/** Dependency-free tests. Run: javac *.java && java BTreeTest */
public final class BTreeTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    /** Checks every B-tree property; returns false on the first violation. */
    static boolean valid(BTree tr, List<Integer> keys) {
        Set<Integer> depths = new HashSet<>();
        if (!walk(tr, tr.root, 0, null, null, depths)) return false;
        if (depths.size() != 1 || depths.iterator().next() != tr.height()) return false;
        List<Integer> s = new ArrayList<>(keys);
        Collections.sort(s);
        if (!tr.inorder().equals(s)) return false;
        int n = keys.size();
        return n == 0 || tr.height() <= Math.log((n + 1) / 2.0) / Math.log(tr.t) + 1e-9;
    }

    static boolean walk(BTree tr, BTree.Node x, int depth, Integer lo, Integer hi, Set<Integer> depths) {
        int t = tr.t;
        if (x != tr.root && x.n() < t - 1) return false;
        if (x.n() > 2 * t - 1) return false;
        for (int i = 0; i < x.n(); i++) {
            int k = x.keys.get(i);
            if (i > 0 && x.keys.get(i - 1) > k) return false;
            if ((lo != null && k < lo) || (hi != null && k > hi)) return false;
        }
        if (x.leaf) { depths.add(depth); return x.c.isEmpty(); }
        if (x.c.size() != x.n() + 1) return false;
        for (int i = 0; i <= x.n(); i++) {
            Integer a = i == 0 ? lo : x.keys.get(i - 1), b = i == x.n() ? hi : x.keys.get(i);
            if (!walk(tr, x.c.get(i), depth + 1, a, b, depths)) return false;
        }
        return true;
    }

    public static void main(String[] args) throws Exception {
        boolean threw = false;
        try { new BTree(1); } catch (IllegalArgumentException e) { threw = true; }
        check(threw, "t >= 2");
        BTree e = new BTree(2);
        check(e.search(5) == null && valid(e, List.of()), "empty");
        BTree r = new BTree(2);
        for (int k = 1; k <= 4; k++) r.insert(k);
        check(r.height() == 1 && r.root.keys.equals(List.of(2)) && r.splits == 1, "root split");

        Random rng = new Random(44);
        for (int t = 2; t <= 4; t++) {
            for (int trial = 0; trial < 40; trial++) {
                BTree tr = new BTree(t);
                List<Integer> keys = new ArrayList<>();
                boolean ok = true;
                int len = rng.nextInt(121);
                for (int j = 0; j < len; j++) {
                    int k = rng.nextInt(201);
                    tr.insert(k);
                    keys.add(k);
                    ok &= valid(tr, keys);
                }
                Set<Integer> present = new HashSet<>(keys);
                for (int k = -1; k <= 201; k++) ok &= (tr.search(k) != null) == present.contains(k);
                check(ok, "random t=" + t + " trial " + trial);
            }
        }

        BTree tr = new BTree(BTree.T);
        List<Integer> keys = new ArrayList<>();
        for (String[] row : BTree.load(Path.of("../data/accounts.csv")))
            if (row[0].equals("insert")) { tr.insert(Integer.parseInt(row[1])); keys.add(Integer.parseInt(row[1])); }
        check(valid(tr, keys), "accounts valid");
        check(tr.root.keys.equals(List.of(5021)) && tr.height() == 2, "accounts root and height");
        check(tr.splits == 5 && tr.diskReads == 12 && tr.diskWrites == 28, "accounts counters");
        check(tr.search(5590) != null && tr.lastVisits == 3, "search hit");
        check(tr.search(4000) == null && tr.lastVisits == 3, "search miss");
        System.out.println("All " + passed + " checks passed.");
    }
}
