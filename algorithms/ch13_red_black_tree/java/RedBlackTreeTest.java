import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java RedBlackTreeTest */
public final class RedBlackTreeTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    static List<Integer> keys(RedBlackTree t) {
        List<Integer> out = new ArrayList<>();
        for (RedBlackTree.Node n : t.inorder()) out.add(n.key);
        return out;
    }

    static double lg(double v) { return Math.log(v) / Math.log(2); }

    public static void main(String[] args) throws Exception {
        RedBlackTree e = new RedBlackTree();
        check(e.check() == 0 && e.maximum() == null, "empty");
        RedBlackTree.Node one = e.insert(5, 0);
        check(one.color == RedBlackTree.BLACK && e.check() == 1, "single black root");
        e.delete(one);
        check(e.root == e.nil && e.check() == 0, "delete single");

        RedBlackTree sorted = new RedBlackTree();
        for (int k = 1; k <= 1024; k++) sorted.insert(k, 0);
        check(sorted.check() > 0 && sorted.height() + 1 <= 2 * lg(1025), "sorted inserts stay logarithmic");

        Random rng = new Random(13);
        int[] ins = new int[3], del = new int[4];
        for (int trial = 0; trial < 30; trial++) {
            RedBlackTree t = new RedBlackTree();
            List<Integer> ref = new ArrayList<>();
            int ops = rng.nextInt(301);
            boolean ok = true;
            for (int i = 0; i < ops; i++) {
                if (!ref.isEmpty() && rng.nextDouble() < 0.45) {
                    Integer k = ref.get(rng.nextInt(ref.size()));
                    t.delete(t.search(k));
                    ref.remove(k);
                } else {
                    int k = rng.nextInt(201);
                    t.insert(k, 0);
                    ref.add(k);
                }
                Collections.sort(ref);
                int bh = t.check();                                  // all properties after every operation
                ok &= bh >= 0 && bh == t.blackHeight() && keys(t).equals(ref) && t.size == ref.size();
                if (!ref.isEmpty()) ok &= t.height() + 1 <= 2 * lg(ref.size() + 1) && t.maximum().key == ref.get(ref.size() - 1);
            }
            check(ok, "random trial " + trial);
            for (int c = 0; c < 3; c++) ins[c] += t.insertCases[c];
            for (int c = 0; c < 4; c++) del[c] += t.deleteCases[c];
        }
        check(ins[0] > 0 && ins[1] > 0 && ins[2] > 0 && del[0] > 0 && del[1] > 0 && del[2] > 0 && del[3] > 0, "all fixup cases seen");

        RedBlackTree book = RedBlackTree.replay(RedBlackTree.load(Path.of("../data/bid_book.csv")));
        check(RedBlackTree.report(book).equals(List.of(
                "Bid levels (low to high): 9.54 9.56 9.59 9.61 9.63 9.68",
                "Best bid: RM9.68 x 80 lots",
                "Levels: 6  Height: 2  Black-height: 2",
                "Rotations: 5  Recolourings: 19",
                "Insert fixup cases 1/2/3: 2/1/1  Delete fixup cases 1/2/3/4: 1/1/1/1")), "order book report");
        StringBuilder cols = new StringBuilder();
        for (RedBlackTree.Node n : book.inorder()) cols.append(n.color == RedBlackTree.RED ? 'R' : 'B');
        check(book.root.key == 961 && cols.toString().equals("RBRBBR") && book.check() == 2, "order book colours");
        System.out.println("All " + passed + " checks passed.");
    }
}
