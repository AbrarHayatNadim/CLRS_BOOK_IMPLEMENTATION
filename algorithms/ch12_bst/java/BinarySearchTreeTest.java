import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java BinarySearchTreeTest */
public final class BinarySearchTreeTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    /** Returns node count if the BST property and parent pointers hold, else -1. */
    static int valid(BinarySearchTree.Node<Integer, Integer> x, Integer lo, Integer hi) {
        if (x == null) return 0;
        if ((lo != null && x.key < lo) || (hi != null && x.key > hi)) return -1;
        if ((x.left != null && x.left.p != x) || (x.right != null && x.right.p != x)) return -1;
        int a = valid(x.left, lo, x.key), b = valid(x.right, x.key, hi);
        return a < 0 || b < 0 ? -1 : a + b + 1;
    }

    public static void main(String[] args) throws Exception {
        BinarySearchTree<Integer, Integer> e = new BinarySearchTree<>();
        check(e.search(1) == null && e.height() == -1, "empty");
        BinarySearchTree.Node<Integer, Integer> one = e.insert(1, 0);
        check(BinarySearchTree.successor(one) == null, "single successor");
        e.delete(one);
        check(e.root == null, "delete single");

        int[] base = { 5, 3, 8, 1, 4, 6, 9, 7 };
        for (int victim : new int[] { 1, 4, 6, 3, 5 }) {
            BinarySearchTree<Integer, Integer> t = new BinarySearchTree<>();
            List<Integer> ref = new ArrayList<>();
            for (int k : base) { t.insert(k, k); if (k != victim) ref.add(k); }
            t.delete(t.search(victim));
            Collections.sort(ref);
            check(t.keys().equals(ref) && valid(t.root, null, null) == ref.size(), "delete case " + victim);
        }

        Random rng = new Random(12);
        for (int trial = 0; trial < 40; trial++) {
            BinarySearchTree<Integer, Integer> t = new BinarySearchTree<>();
            List<Integer> ref = new ArrayList<>();
            int ops = rng.nextInt(61);
            boolean ok = true;
            for (int i = 0; i < ops; i++) {
                if (!ref.isEmpty() && rng.nextDouble() < 0.4) {
                    Integer k = ref.get(rng.nextInt(ref.size()));
                    t.delete(t.search(k));
                    ref.remove(k);
                } else {
                    int k = rng.nextInt(51);
                    t.insert(k, k);
                    ref.add(k);
                }
                Collections.sort(ref);
                ok &= valid(t.root, null, null) == ref.size() && t.keys().equals(ref);   // after every operation
            }
            check(ok, "random trial " + trial);
            if (!ref.isEmpty()) {
                check(BinarySearchTree.minimum(t.root).key.equals(ref.get(0)), "min " + trial);
                BinarySearchTree.Node<Integer, Integer> x = BinarySearchTree.maximum(t.root);
                check(x.key.equals(ref.get(ref.size() - 1)), "max " + trial);
                int steps = 0;
                while (BinarySearchTree.predecessor(x) != null) { x = BinarySearchTree.predecessor(x); steps++; }
                check(steps == ref.size() - 1, "predecessor walk " + trial);
            }
        }

        List<String> out = BinarySearchTree.runDesk(BinarySearchTree.load(Path.of("../data/fx_rates.csv")));
        check(out.equals(List.of(
                "Board (in order): AUD CNY EUR GBP IDR JPY KRW SGD THB USD",
                "Height: 4",
                "Search IDR: 0.0003 MYR (5 comparisons)",
                "Search CHF: not quoted (4 comparisons)",
                "First: AUD  Last: USD",
                "Successor of EUR: GBP",
                "Successor of JPY: KRW",
                "After removing JPY and KRW: AUD CNY EUR GBP IDR SGD THB USD  Height: 3  Root: SGD")), "fx desk output");
        System.out.println("All " + passed + " checks passed.");
    }
}
