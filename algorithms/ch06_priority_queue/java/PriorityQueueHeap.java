import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * Max-priority queue on a binary max-heap (CLRS 4th ed., Section 6.5): an emergency
 * department's triage queue. Higher urgency is served first; INCREASE-KEY raises a
 * patient whose condition worsens. A handle map (patient -> slot) finds a patient in O(1).
 *
 * Run: javac PriorityQueueHeap.java && java PriorityQueueHeap ../data/er_triage.csv
 */
public final class PriorityQueueHeap {
    public record Entry(double key, String item) { }

    public record Op(String op, String patient, int priority, String complaint) { }

    public long comparisons, swaps;
    private final List<Entry> a = new ArrayList<>();
    private final Map<String, Integer> where = new HashMap<>();

    static int parent(int i) { return (i - 1) / 2; }   // CLRS: PARENT(i) = floor(i/2)

    public int size() { return a.size(); }

    public List<Entry> entries() { return new ArrayList<>(a); }

    private void swap(int i, int j) {
        Entry t = a.get(i); a.set(i, a.get(j)); a.set(j, t);
        where.put(a.get(i).item(), i);
        where.put(a.get(j).item(), j);
        swaps++;
    }

    /** CLRS MAX-HEAPIFY(A, i). */
    private void maxHeapify(int i) {
        int n = a.size(), l = 2 * i + 1, r = 2 * i + 2, largest = i;
        if (l < n) { comparisons++; if (a.get(l).key() > a.get(largest).key()) largest = l; }
        if (r < n) { comparisons++; if (a.get(r).key() > a.get(largest).key()) largest = r; }
        if (largest != i) { swap(i, largest); maxHeapify(largest); }
    }

    /** CLRS MAX-HEAP-MAXIMUM(A). */
    public Entry maximum() {
        if (a.isEmpty()) throw new IllegalStateException("heap underflow");
        return a.get(0);
    }

    /** CLRS MAX-HEAP-EXTRACT-MAX(A). */
    public Entry extractMax() {
        Entry top = maximum();
        Entry last = a.remove(a.size() - 1);           // A[1] = A[n]; n = n - 1
        where.remove(top.item());
        if (!a.isEmpty()) {
            a.set(0, last);
            where.put(last.item(), 0);
            maxHeapify(0);
        }
        return top;
    }

    /** CLRS MAX-HEAP-INCREASE-KEY(A, x, k). */
    public void increaseKey(String item, double key) {
        int i = where.get(item);
        if (key < a.get(i).key()) throw new IllegalArgumentException("new key is smaller than current key");
        a.set(i, new Entry(key, item));
        while (i > 0) {                               // while i > 1 and A[PARENT(i)].key < A[i].key
            comparisons++;
            if (!(a.get(parent(i)).key() < a.get(i).key())) break;
            swap(i, parent(i));
            i = parent(i);
        }
    }

    /** CLRS MAX-HEAP-INSERT(A, x, n): add with key -infinity, then INCREASE-KEY. */
    public void insert(String item, double key) {
        if (where.containsKey(item)) throw new IllegalArgumentException(item + " already queued");
        a.add(new Entry(Double.NEGATIVE_INFINITY, item));
        where.put(item, a.size() - 1);
        increaseKey(item, key);
    }

    boolean isHeap() {
        for (int c = 1; c < a.size(); c++) if (a.get(parent(c)).key() < a.get(c).key()) return false;
        for (Map.Entry<String, Integer> e : where.entrySet()) if (!a.get(e.getValue()).item().equals(e.getKey())) return false;
        return where.size() == a.size();
    }

    static List<Op> load(Path csv) throws IOException {
        List<Op> out = new ArrayList<>();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",", -1);
            out.add(new Op(f[0], f[1], f[2].isEmpty() ? 0 : Integer.parseInt(f[2]), f[3]));
        }
        return out;
    }

    /** Replay the triage log; returns the served patients in order. */
    static List<Entry> run(List<Op> ops, PriorityQueueHeap pq) {
        List<Entry> served = new ArrayList<>();
        for (Op op : ops) {
            switch (op.op()) {
                case "INSERT" -> pq.insert(op.patient(), op.priority());
                case "INCREASE" -> pq.increaseKey(op.patient(), op.priority());
                case "EXTRACT" -> served.add(pq.extractMax());
                default -> throw new IllegalArgumentException(op.op());
            }
        }
        return served;
    }

    private static String fmt(List<Entry> es) {
        List<String> s = new ArrayList<>();
        for (Entry e : es) s.add(String.format("%s (%.0f)", e.item(), e.key()));
        return String.join(", ", s);
    }

    public static void main(String[] args) throws IOException {
        List<Op> ops = load(Path.of(args.length > 0 ? args[0] : "../data/er_triage.csv"));
        PriorityQueueHeap pq = new PriorityQueueHeap();
        List<Entry> served = run(ops, pq);
        List<Entry> waiting = pq.entries();
        waiting.sort((x, y) -> x.key() != y.key() ? Double.compare(y.key(), x.key()) : x.item().compareTo(y.item()));
        System.out.println("Served in order: " + fmt(served));
        System.out.println("Still waiting: " + fmt(waiting));
        System.out.println("Comparisons: " + pq.comparisons + "  Swaps: " + pq.swaps);
    }
}
