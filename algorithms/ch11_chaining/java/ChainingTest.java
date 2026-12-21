import java.nio.file.Path;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java ChainingTest */
public final class ChainingTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    public static void main(String[] args) throws Exception {
        check(Chaining.stringKey("") == 0, "key empty");
        check(Chaining.stringKey("a") == 97, "key a");
        check(Chaining.stringKey("ab") == 97 * 128 + 98, "key ab");
        check(Chaining.stringKey("priya@mail.my") == 2093518601L, "key priya (same as Python)");
        check(Chaining.stringKey("tan@mail.my") == 2056231385L, "key tan (same as Python)");

        Chaining.Table one = new Chaining.Table(1);
        check(one.get("a") == null && !one.delete("a"), "empty table, delete missing");
        one.put("a", 1);
        check(Objects.equals(one.get("a"), 1), "single put/get");
        check(one.delete("a") && one.size() == 0, "single delete");
        try { new Chaining.Table(0); check(false, "m=0 rejected"); } catch (IllegalArgumentException e) { check(true, "m=0 rejected"); }

        Chaining.Table c = new Chaining.Table(1);
        for (String k : new String[] { "a", "b", "c", "d" }) c.insert(k, k);
        StringBuilder sb = new StringBuilder();
        for (Chaining.Node x : c.chain(0)) sb.append(x.key());
        check(sb.toString().equals("dcba"), "head insertion");
        c.delete("c"); c.delete("d"); c.delete("a");
        check(c.chain(0).size() == 1 && c.chain(0).get(0).key().equals("b"), "unlink middle/head/tail");

        Random rng = new Random(24);
        for (int m : new int[] { 1, 2, 5, 7, 13 }) {
            Chaining.Table t = new Chaining.Table(m);
            Map<String, Integer> ref = new HashMap<>();
            boolean ok = true;
            for (int i = 0; i < 600; i++) {
                String k = "c" + rng.nextInt(41) + "@bank.my";
                double r = rng.nextDouble();
                if (r < 0.45) { int v = rng.nextInt(1000); t.put(k, v); ref.put(k, v); }
                else if (r < 0.7) ok &= t.delete(k) == (ref.remove(k) != null);
                else ok &= Objects.equals(t.get(k), ref.get(k));
                ok &= t.size() == ref.size();
            }
            Map<String, Object> got = new HashMap<>();
            for (int j = 0; j < m; j++) for (Chaining.Node x : t.chain(j)) { got.put(x.key(), x.value()); ok &= t.h(x.key()) == j; }
            check(ok && got.equals(new HashMap<String, Object>(ref)), "random vs HashMap m=" + m);
        }

        for (int m : new int[] { 50, 100, 400 }) {
            Chaining.Table t = new Chaining.Table(m);
            for (int i = 0; i < 400; i++) t.insert("acct" + i, 1);
            check(Math.abs(t.loadFactor() - 400.0 / m) < 1e-12, "load factor m=" + m);
            t.comparisons = 0;
            for (int i = 0; i < 400; i++) t.search("missing" + i);
            check(t.comparisons / 400.0 < 2.0 * t.loadFactor() + 1, "unsuccessful search ~ alpha, m=" + m);
        }

        List<Chaining.Op> ops = Chaining.load(Path.of("../data/customers.csv"));
        Chaining.Table t = new Chaining.Table(7);
        Chaining.Summary s = Chaining.run(ops, t);
        int[] lens = new int[7];
        for (int j = 0; j < 7; j++) lens[j] = t.chain(j).size();
        check(java.util.Arrays.equals(lens, new int[] { 1, 0, 2, 1, 1, 2, 2 }), "customers chain lengths");
        check(t.chain(6).get(0).key().equals("hafiz@mail.my") && t.chain(6).get(1).key().equals("farid@mail.my"), "customers chain 6");
        check(t.size() == 9 && s.added == 10 && s.hits == 1 && s.misses == 1 && s.deleted == 1 && s.deleteMissing == 1, "customers counts");
        check(t.comparisons == 10, "customers comparisons");
        System.out.println("All " + passed + " checks passed.");
    }
}
