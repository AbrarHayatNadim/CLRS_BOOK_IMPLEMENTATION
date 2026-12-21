import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java InorderTreeWalkTest */
public final class InorderTreeWalkTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    static List<Integer> walk(InorderTreeWalk.Node root) {
        List<Integer> out = new ArrayList<>();
        InorderTreeWalk.inorderTreeWalk(root, n -> out.add(n.key));
        return out;
    }

    public static void main(String[] args) throws Exception {
        check(walk(null).isEmpty(), "empty");
        List<long[]> path = new ArrayList<>();
        for (int k = 0; k < 10; k++) path.add(new long[] { k, 0 });
        InorderTreeWalk.Node p = InorderTreeWalk.build(path);
        check(InorderTreeWalk.height(p) == 9 && walk(p).size() == 10, "degenerate path");

        Random rng = new Random(29);
        for (int n = 0; n < 80; n++) {
            List<long[]> rows = new ArrayList<>();
            List<Integer> keys = new ArrayList<>();
            long sum = 0;
            for (int i = 0; i < n; i++) { int k = rng.nextInt(100); rows.add(new long[] { k, k }); keys.add(k); sum += k; }
            InorderTreeWalk.Node root = InorderTreeWalk.build(rows);
            Collections.sort(keys);
            check(walk(root).equals(keys), "sorted n=" + n);
            List<Integer> it = new ArrayList<>();
            for (InorderTreeWalk.Node x : InorderTreeWalk.inorderIterative(root)) it.add(x.key);
            check(it.equals(keys), "iterative n=" + n);
            check(InorderTreeWalk.subtreeTotal(root) == sum, "postorder total n=" + n);
        }

        List<String> out = InorderTreeWalk.report(InorderTreeWalk.load(Path.of("../data/accounts.csv")));
        check(out.equals(List.of(
                "Report: 1988 RM12500, 2675 RM830, 3104 RM45200, 4450 RM7600, 5021 RM21050, 6032 RM3300, 7710 RM98000, 8890 RM15420",
                "Accounts: 8  Total: RM203900  Height: 3",
                "Preorder (backup): 5021 3104 1988 2675 4450 7710 6032 8890",
                "Postorder: 2675 1988 4450 3104 6032 8890 7710 5021",
                "Left subtree total: RM66130  Right subtree total: RM116720")), "account report");
        System.out.println("All " + passed + " checks passed.");
    }
}
