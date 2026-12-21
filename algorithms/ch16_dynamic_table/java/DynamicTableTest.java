import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java DynamicTableTest */
public final class DynamicTableTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    public static void main(String[] args) throws Exception {
        DynamicTable e = new DynamicTable();
        check(e.size() == 0 && e.potential2() == 0, "empty");
        boolean threw = false;
        try { e.delete("x"); } catch (IllegalArgumentException ex) { threw = true; }
        check(threw, "delete missing");
        e.insert("a");
        check(e.size() == 1 && e.history.get(0).actual() == 1, "first insert");
        e.insert("b");
        check(e.size() == 2 && e.history.get(1).actual() == 2, "expand 1 -> 2");

        Random rng = new Random(41);
        for (int trial = 0; trial < 200; trial++) {
            DynamicTable t = new DynamicTable();
            List<String> ref = new ArrayList<>();
            int label = 0, ins = 0, dels = 0, amort2 = 0, len = rng.nextInt(121);
            double p = new double[] { 0.3, 0.5, 0.7 }[rng.nextInt(3)];
            boolean ok = true;
            for (int i = 0; i < len; i++) {
                DynamicTable.Record r;
                if (ref.isEmpty() || rng.nextDouble() < p) {
                    r = t.insert("x" + label); ref.add("x" + label); label++; ins++;
                    ok &= r.amortized2() <= 6;
                } else {
                    String x = ref.get(rng.nextInt(ref.size()));
                    r = t.delete(x); ref.remove(x); dels++;
                    ok &= r.amortized2() <= 4;
                }
                amort2 += r.amortized2();
                List<String> a = new ArrayList<>(t.items()), b = new ArrayList<>(ref);
                Collections.sort(a); Collections.sort(b);
                ok &= a.equals(b) && t.num() == ref.size() && t.potential2() >= 0;
                ok &= t.num() == 0 || (t.num() <= t.size() && 4 * t.num() >= t.size());
                ok &= t.size() == 0 || (t.size() & (t.size() - 1)) == 0;
                ok &= 2 * t.totalActual() == amort2 - t.potential2();
                ok &= t.totalActual() <= 3 * ins + 2 * dels;
            }
            check(ok, "random trial " + trial);
        }

        DynamicTable t = DynamicTable.run(DynamicTable.load(Path.of("../data/transfers.csv")));
        check(t.totalActual() == 36, "transfers total");
        int[] sizes = { 1, 2, 4, 4, 8, 8, 8, 8, 16, 16, 16, 16, 16, 16, 8, 8, 4 };
        boolean ok = true;
        for (int i = 0; i < sizes.length; i++) ok &= t.history.get(i).size() == sizes[i];
        check(ok, "transfers sizes");
        check(t.items().equals(List.of("T6")), "transfers remaining");
        System.out.println("All " + passed + " checks passed.");
    }
}
