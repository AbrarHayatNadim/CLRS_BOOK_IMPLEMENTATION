import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java MultipopStackTest */
public final class MultipopStackTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    public static void main(String[] args) throws Exception {
        MultipopStack e = new MultipopStack();
        check(e.multipop(3).isEmpty() && e.history.get(0).actual() == 0, "multipop on empty costs 0");
        boolean threw = false;
        try { e.pop(); } catch (IllegalStateException ex) { threw = true; }
        check(threw, "pop underflow");
        e.push("a"); e.push("b");
        check(e.multipop(10).equals(List.of("b", "a")) && e.stackEmpty(), "k > s");

        Random rng = new Random(16);
        for (int trial = 0; trial < 200; trial++) {
            MultipopStack st = new MultipopStack();
            ArrayList<String> ref = new ArrayList<>();
            int label = 0, pushes = 0;
            int len = rng.nextInt(61);
            boolean ok = true;
            for (int i = 0; i < len; i++) {
                double r = rng.nextDouble();
                if (r < 0.55) { st.push("x" + label); ref.add("x" + label); label++; pushes++; }
                else if (r < 0.75 && !ref.isEmpty()) ok &= st.pop().equals(ref.remove(ref.size() - 1));
                else {
                    int k = rng.nextInt(9);
                    List<String> exp = new ArrayList<>();
                    for (int j = 0; j < k && !ref.isEmpty(); j++) exp.add(ref.remove(ref.size() - 1));
                    ok &= st.multipop(k).equals(exp);
                }
                MultipopStack.Record rec = st.history.get(st.history.size() - 1);
                int want = rec.op().equals("push") ? 2 : 0;
                ok &= st.items().equals(ref) && rec.amortized() == want && rec.size() == ref.size();
                ok &= st.totalActual() <= 2 * pushes && st.totalActual() <= 2 * st.history.size();
                ok &= st.totalActual() == st.totalAmortized() - ref.size();
            }
            check(ok, "random trial " + trial);
        }

        MultipopStack s = MultipopStack.run(MultipopStack.load(Path.of("../data/session_orders.csv")));
        check(s.history.size() == 12, "session ops");
        check(s.totalActual() == 17 && s.totalAmortized() == 18, "session totals");
        check(s.history.get(4).popped().equals(List.of("O4", "O3", "O2")), "first multipop");
        check(s.items().equals(List.of("O9")), "still open");
        System.out.println("All " + passed + " checks passed.");
    }
}
