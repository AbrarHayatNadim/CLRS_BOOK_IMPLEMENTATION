import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java DisjointSetForestTest */
public final class DisjointSetForestTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    static int[] bruteLabels(int n, List<int[]> pairs) {
        int[] label = new int[n];
        for (int i = 0; i < n; i++) label[i] = i;
        boolean changed = true;
        while (changed) {
            changed = false;
            for (int[] e : pairs) {
                int m = Math.min(label[e[0]], label[e[1]]);
                if (label[e[0]] != m || label[e[1]] != m) { label[e[0]] = label[e[1]] = m; changed = true; }
            }
        }
        return label;
    }

    static boolean forestOk(DisjointSetForest<Integer> ds) {
        java.util.Map<Integer, Integer> size = new java.util.HashMap<>();
        for (Integer x : ds.p.keySet()) {
            Integer r = x;
            while (!ds.p.get(r).equals(r)) r = ds.p.get(r);
            size.merge(r, 1, Integer::sum);
            if (!ds.p.get(x).equals(x) && ds.rank.get(x) >= ds.rank.get(ds.p.get(x))) return false;
        }
        for (var e : size.entrySet()) if ((1 << ds.rank.get(e.getKey())) > e.getValue()) return false;
        return true;
    }

    public static void main(String[] args) throws Exception {
        DisjointSetForest<String> s = new DisjointSetForest<>();
        s.makeSet("a");
        check(s.findSet("a").equals("a"), "singleton");
        boolean threw = false;
        try { s.makeSet("a"); } catch (IllegalArgumentException e) { threw = true; }
        check(threw, "duplicate make-set");
        s.makeSet("b");
        check(s.union("a", "b") && !s.union("b", "a"), "union then same set");

        DisjointSetForest<Integer> c = new DisjointSetForest<>();
        for (int x = 0; x < 4; x++) c.makeSet(x);
        c.union(0, 1); c.union(2, 3); c.union(1, 3);
        check(c.p.get(3) == 3 && c.rank.get(3) == 2 && c.p.get(0) == 1, "rank 2, node 0 at depth 2");
        check(c.findSet(0) == 3 && c.p.get(0) == 3 && c.compressed == 1, "path compression");

        Random rng = new Random(45);
        for (int trial = 0; trial < 150; trial++) {
            int n = 1 + rng.nextInt(40);
            DisjointSetForest<Integer> ds = new DisjointSetForest<>();
            for (int x = 0; x < n; x++) ds.makeSet(x);
            List<int[]> pairs = new ArrayList<>();
            boolean ok = true;
            int m = rng.nextInt(2 * n + 1);
            for (int j = 0; j < m; j++) {
                int a = rng.nextInt(n), b = rng.nextInt(n);
                ds.union(a, b);
                pairs.add(new int[] { a, b });
                ok &= forestOk(ds);
                int[] label = bruteLabels(n, pairs);
                for (int q = 0; q < 5; q++) {
                    int x = rng.nextInt(n), y = rng.nextInt(n);
                    ok &= (ds.findSet(x).equals(ds.findSet(y))) == (label[x] == label[y]);
                    ok &= ds.p.get(x).equals(ds.findSet(x));
                }
            }
            HashSet<Integer> labels = new HashSet<>();
            for (int v : bruteLabels(n, pairs)) labels.add(v);
            ok &= ds.groups().size() == labels.size() && ds.maxRank() <= 31 - Integer.numberOfLeadingZeros(n);
            check(ok, "random trial " + trial);
        }

        List<String[]> unions = new ArrayList<>();
        DisjointSetForest<String> ds = DisjointSetForest.resolve(
                DisjointSetForest.load(Path.of("../data/customer_records.csv")), unions);
        check(unions.size() == 6 && ds.links == 6 && ds.compressed == 1 && ds.maxRank() == 2, "records counters");
        check(DisjointSetForest.fmt(ds.groups()).equals("{R1, R2, R3, R4, R5, R7}  {R6, R8}  {R9}"), "records groups");
        System.out.println("All " + passed + " checks passed.");
    }
}
