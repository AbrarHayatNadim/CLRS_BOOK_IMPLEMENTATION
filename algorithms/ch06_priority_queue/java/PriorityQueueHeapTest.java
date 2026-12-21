import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java PriorityQueueHeapTest */
public final class PriorityQueueHeapTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    public static void main(String[] args) throws Exception {
        PriorityQueueHeap empty = new PriorityQueueHeap();
        boolean threw = false;
        try { empty.extractMax(); } catch (IllegalStateException e) { threw = true; }
        check(threw, "underflow");

        PriorityQueueHeap one = new PriorityQueueHeap();
        one.insert("a", 5);
        check(one.extractMax().item().equals("a") && one.size() == 0, "one item");

        threw = false;
        PriorityQueueHeap dec = new PriorityQueueHeap();
        dec.insert("a", 5);
        try { dec.increaseKey("a", 3); } catch (IllegalArgumentException e) { threw = true; }
        check(threw, "increase-key rejects a decrease");

        Random rng = new Random(10);
        for (int trial = 0; trial < 40; trial++) {
            PriorityQueueHeap pq = new PriorityQueueHeap();
            Map<String, Double> keys = new HashMap<>();
            int next = 0;
            boolean valid = true, maxOk = true;
            for (int step = 0; step < 120; step++) {
                double r = rng.nextDouble();
                if (r < 0.5 || keys.isEmpty()) {
                    String name = "x" + next++; double k = rng.nextInt(51);
                    pq.insert(name, k); keys.put(name, k);
                } else if (r < 0.75) {
                    List<String> names = new ArrayList<>(keys.keySet()); Collections.sort(names);
                    String name = names.get(rng.nextInt(names.size()));
                    double k = keys.get(name) + rng.nextInt(21);
                    pq.increaseKey(name, k); keys.put(name, k);
                } else {
                    PriorityQueueHeap.Entry e = pq.extractMax();
                    maxOk &= e.key() == Collections.max(keys.values());
                    maxOk &= keys.remove(e.item()) == e.key();
                }
                valid &= pq.isHeap();
            }
            check(maxOk, "trial " + trial + ": every extract returns the max");
            check(valid, "trial " + trial + ": heap property and handles stay valid");
        }

        PriorityQueueHeap pq = new PriorityQueueHeap();
        List<PriorityQueueHeap.Entry> served = PriorityQueueHeap.run(PriorityQueueHeap.load(Path.of("../data/er_triage.csv")), pq);
        StringBuilder sb = new StringBuilder();
        for (PriorityQueueHeap.Entry e : served) sb.append(e.item()).append((int) e.key()).append(' ');
        check(sb.toString().equals("P590 P385 P275 P460 "), "served order");
        check(pq.size() == 3 && pq.maximum().item().equals("P6"), "waiting room");
        check(pq.comparisons == 18 && pq.swaps == 9, "triage counts");
        System.out.println("All " + passed + " checks passed.");
    }
}
