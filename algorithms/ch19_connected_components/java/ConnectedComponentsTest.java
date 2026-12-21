import java.nio.file.Path;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java ConnectedComponentsTest */
public final class ConnectedComponentsTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    static int[] bfsLabels(int n, List<List<Integer>> edges) {
        List<List<Integer>> adj = new ArrayList<>();
        for (int i = 0; i < n; i++) adj.add(new ArrayList<>());
        for (List<Integer> e : edges) { adj.get(e.get(0)).add(e.get(1)); adj.get(e.get(1)).add(e.get(0)); }
        int[] label = new int[n];
        java.util.Arrays.fill(label, -1);
        for (int s = 0; s < n; s++) {
            if (label[s] >= 0) continue;
            label[s] = s;
            ArrayDeque<Integer> q = new ArrayDeque<>(List.of(s));
            while (!q.isEmpty()) for (int w : adj.get(q.poll())) if (label[w] < 0) { label[w] = s; q.add(w); }
        }
        return label;
    }

    public static void main(String[] args) throws Exception {
        check(new ConnectedComponents<String>(List.of(), List.of()).groups().isEmpty(), "empty graph");
        ConnectedComponents<String> one = new ConnectedComponents<>(List.of("a"), List.of());
        check(one.groups().size() == 1 && one.sameComponent("a", "a"), "single vertex");
        ConnectedComponents<String> two = new ConnectedComponents<>(List.of("a", "b"),
                List.of(List.of("a", "a"), List.of("a", "b"), List.of("b", "a")));
        check(two.groups().size() == 1 && two.unions == 1, "self-loop and parallel edges");

        Random rng = new Random(46);
        for (int trial = 0; trial < 200; trial++) {
            int n = 1 + rng.nextInt(30), m = rng.nextInt(2 * n + 1);
            List<Integer> vs = new ArrayList<>();
            for (int i = 0; i < n; i++) vs.add(i);
            List<List<Integer>> edges = new ArrayList<>();
            for (int j = 0; j < m; j++) edges.add(List.of(rng.nextInt(n), rng.nextInt(n)));
            ConnectedComponents<Integer> cc = new ConnectedComponents<>(vs, edges);
            int[] lab = bfsLabels(n, edges);
            boolean ok = true;
            for (int a = 0; a < n; a++) for (int b = 0; b < n; b++) ok &= cc.sameComponent(a, b) == (lab[a] == lab[b]);
            HashSet<Integer> k = new HashSet<>();
            for (int l : lab) k.add(l);
            ok &= cc.groups().size() == k.size() && cc.unions == n - k.size();
            check(ok, "random vs BFS " + trial);
        }

        List<String> accs = new ArrayList<>();
        List<List<String>> edges = ConnectedComponents.load(Path.of("../data/device_logins.csv"), accs);
        ConnectedComponents<String> cc = new ConnectedComponents<>(accs, edges);
        check(accs.size() == 9 && edges.size() == 7 && cc.unions == 5, "fraud data counts");
        check(ConnectedComponents.fmt(cc.groups()).equals("{A1, A2, A3}  {A4, A5, A8}  {A6, A7}  {A9}"), "fraud rings");
        check(cc.sameComponent("A1", "A3") && !cc.sameComponent("A2", "A8"), "same-component queries");
        System.out.println("All " + passed + " checks passed.");
    }
}
