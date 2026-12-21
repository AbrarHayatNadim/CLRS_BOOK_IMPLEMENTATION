import java.nio.file.Path;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.Random;
import java.util.TreeSet;

/** Dependency-free tests. Run: javac *.java && java OpenAddressingTest */
public final class OpenAddressingTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    static boolean reachable(OpenAddressing.Table t, int m) {
        for (int q = 0; q < m; q++) {
            OpenAddressing.Entry e = t.slot(q);
            if (e == null || e == OpenAddressing.DELETED) continue;
            for (int i = 0; i < m; i++) {
                int p = t.probe(e.key(), i);
                if (p == q) break;
                if (t.slot(p) == null) return false;
            }
        }
        return true;
    }

    public static void main(String[] args) throws Exception {
        check(OpenAddressing.stringKey("net") == 1815284 && OpenAddressing.stringKey("gross") == 2119956991L, "keys same as Python");
        OpenAddressing.Table t = new OpenAddressing.Table(13, 11);
        check(t.h1("net") == 3 && t.h2("net") == 10, "h1, h2");
        check(t.probe("net", 0) == 3 && t.probe("net", 1) == 0 && t.probe("net", 2) == 10 && t.probe("net", 3) == 7, "probe sequence");
        for (String name : new String[] { "rate", "x", "payroll_total", "aaaaaaaaaaaaaaaaaaaa" }) {
            TreeSet<Integer> seen = new TreeSet<>();
            for (int i = 0; i < 13; i++) seen.add(t.probe(name, i));
            check(seen.size() == 13, "probe permutation " + name);
        }

        check(t.search("x") < 0 && !t.delete("x"), "empty table, delete missing");
        t.insert("x", 1);
        check(Objects.equals(t.get("x"), 1), "single insert");
        check(t.delete("x") && t.get("x") == null && t.slot(t.probe("x", 0)) == OpenAddressing.DELETED && t.size() == 0, "tombstone");

        OpenAddressing.Table full = new OpenAddressing.Table(7, 5);
        for (int i = 0; i < 7; i++) full.insert("v" + i, i);
        check(full.loadFactor() == 1.0, "full load factor");
        try { full.insert("extra", 0); check(false, "overflow"); } catch (OpenAddressing.TableOverflow e) { check(true, "overflow"); }
        check(full.search("extra") < 0, "miss on full table");
        full.delete("v3"); full.insert("extra", 0);
        check(Objects.equals(full.get("extra"), 0), "tombstone reused");

        OpenAddressing.Table s = new OpenAddressing.Table(13, 11);
        for (String k : new String[] { "rate", "hours", "gross", "epf", "socso", "eis", "tax", "net", "bonus" }) s.insert(k, 0);
        s.delete("hours");
        check(s.search("net") == 7, "search passes tombstone");
        s.clearSlot(0);
        check(s.search("net") < 0, "naive deletion would lose net");

        Random rng = new Random(26);
        int[][] sizes = { { 13, 11 }, { 31, 29 }, { 7, 5 } };
        for (int[] sz : sizes) {
            int m = sz[0];
            OpenAddressing.Table r = new OpenAddressing.Table(m, sz[1]);
            Map<String, Integer> ref = new HashMap<>();
            boolean ok = true;
            for (int i = 0; i < 800; i++) {
                String k = "id" + rng.nextInt(2 * m + 1);
                double x = rng.nextDouble();
                if (x < 0.45 && (ref.containsKey(k) || ref.size() < m)) { int v = rng.nextInt(100); r.put(k, v); ref.put(k, v); }
                else if (x < 0.7) ok &= r.delete(k) == (ref.remove(k) != null);
                else ok &= Objects.equals(r.get(k), ref.get(k));
                ok &= r.size() == ref.size() && reachable(r, m);
            }
            for (Map.Entry<String, Integer> e : ref.entrySet()) ok &= Objects.equals(r.get(e.getKey()), e.getValue());
            check(ok, "random vs HashMap m=" + m);
        }

        for (double alpha : new double[] { 0.25, 0.5, 0.75 }) {
            OpenAddressing.Table big = new OpenAddressing.Table(1009, 1007);
            for (int i = 0; i < (int) (alpha * 1009); i++) big.insert("k" + rng.nextInt(1_000_000_000) + "_" + i, i);
            big.probes = 0;
            for (int i = 0; i < 2000; i++) big.search("absent" + i);
            check(big.probes / 2000.0 < 1.5 / (1 - alpha), "unsuccessful probes ~ 1/(1-alpha) at " + alpha);
        }

        List<OpenAddressing.Op> ops = OpenAddressing.load(Path.of("../data/symbols.csv"));
        OpenAddressing.Table sym = new OpenAddressing.Table(13, 11);
        String res = String.join(" ", OpenAddressing.run(ops, sym));
        check(res.equals("rate@8(1) hours@0(1) gross@9(1) epf@2(2) socso@10(1) eis@3(3) tax@5(2) "
                + "net@7(4) bonus@6(2) net?7(4) pcb?miss(3) hours-ok(1) net?7(4) allow@0(1)"), "symbols requests");
        check(sym.size() == 9 && sym.probes == 30, "symbols counts");
        System.out.println("All " + passed + " checks passed.");
    }
}
