import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java OrderStatisticTreeTest */
public final class OrderStatisticTreeTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    static OrderStatisticTree.Entry e(int v) { return new OrderStatisticTree.Entry(-v, "t"); }   // ascending by v

    public static void main(String[] args) throws Exception {
        OrderStatisticTree t0 = new OrderStatisticTree();
        check(t0.check() == 0, "empty");
        boolean threw = false;
        try { t0.osSelect(t0.root, 1); } catch (IndexOutOfBoundsException ex) { threw = true; }
        check(threw, "select on empty throws");
        OrderStatisticTree.Node one = t0.insert(e(7));
        check(t0.osSelect(t0.root, 1) == one && t0.osRank(one) == 1, "single");
        t0.delete(one);
        check(t0.root == t0.nil && t0.check() == 0, "delete single");

        Random rng = new Random(42);
        for (int trial = 0; trial < 30; trial++) {
            OrderStatisticTree t = new OrderStatisticTree();
            List<Integer> ref = new ArrayList<>();
            int ops = rng.nextInt(251);
            boolean ok = true;
            for (int i = 0; i < ops; i++) {
                if (!ref.isEmpty() && rng.nextDouble() < 0.4) {
                    Integer k = ref.get(rng.nextInt(ref.size()));
                    t.delete(t.search(e(k)));
                    ref.remove(k);
                } else {
                    int k = rng.nextInt(1000);
                    if (ref.contains(k)) continue;
                    t.insert(e(k));
                    ref.add(k);
                }
                Collections.sort(ref);
                ok &= t.check() >= 0 && (ref.isEmpty() ? t.root == t.nil : t.root.size == ref.size());   // after every op
            }
            check(ok, "invariants trial " + trial);
            boolean sel = true;
            for (int i = 1; i <= ref.size(); i++) {
                int k = ref.get(i - 1);
                sel &= t.osSelect(t.root, i).key.equals(e(k)) && t.osRank(t.search(e(k))) == i;
            }
            check(sel, "select/rank trial " + trial);
        }

        OrderStatisticTree.Leaderboard lb = new OrderStatisticTree.Leaderboard();
        List<String> out = OrderStatisticTree.run(OrderStatisticTree.load(Path.of("../data/leaderboard.csv")), lb);
        check(out.equals(List.of(
                "Teams: 8  Height: 3",
                "6th place (last finals spot): UTM +8.70%",
                "Rank of DU: 5 of 8",
                "After UKM posts +16.20%: rank of UKM 1, rank of DU 6, 6th place DU",
                "Top 3: UKM, USM, NSU  Rotations: 2")), "leaderboard output");
        check(lb.t.check() > 0, "leaderboard invariants");
        System.out.println("All " + passed + " checks passed.");
    }
}
