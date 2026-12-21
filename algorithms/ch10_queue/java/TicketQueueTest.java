import java.nio.file.Path;
import java.util.ArrayDeque;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java TicketQueueTest */
public final class TicketQueueTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    public static void main(String[] args) throws Exception {
        TicketQueue.Queue<String> q = new TicketQueue.Queue<>(4);
        check(q.queueEmpty(), "new queue empty");
        try { q.dequeue(); check(false, "underflow"); } catch (TicketQueue.QueueUnderflow e) { check(true, "underflow"); }
        q.enqueue("a"); q.enqueue("b"); q.enqueue("c");
        check(q.queueFull(), "holds n - 1");
        try { q.enqueue("d"); check(false, "overflow"); } catch (TicketQueue.QueueOverflow e) { check(q.size() == 3, "overflow"); }
        check(q.dequeue().equals("a") && q.dequeue().equals("b") && q.dequeue().equals("c") && q.queueEmpty(), "FIFO");

        Random rng = new Random(6);
        for (int n : new int[] { 2, 3, 5, 8 }) {
            TicketQueue.Queue<Integer> t = new TicketQueue.Queue<>(n);
            ArrayDeque<Integer> ref = new ArrayDeque<>();
            boolean ok = true;
            for (int k = 0; k < 3000; k++) {
                if (rng.nextDouble() < 0.5) {
                    int x = rng.nextInt(100);
                    if (ref.size() == n - 1) {
                        try { t.enqueue(x); ok = false; } catch (TicketQueue.QueueOverflow e) { /* expected */ }
                    } else { t.enqueue(x); ref.addLast(x); }
                } else if (ref.isEmpty()) {
                    try { t.dequeue(); ok = false; } catch (TicketQueue.QueueUnderflow e) { /* expected */ }
                } else ok &= t.dequeue().equals(ref.pollFirst());
                ok &= t.size() == ref.size() && t.queueEmpty() == ref.isEmpty() && t.queueFull() == (ref.size() == n - 1);
                ok &= t.head >= 0 && t.head < n && t.tail >= 0 && t.tail < n;
            }
            check(ok, "random ops vs ArrayDeque n=" + n);
        }

        List<TicketQueue.Row> log = TicketQueue.load(Path.of("../data/desk_log.csv"));
        TicketQueue.Report rep = TicketQueue.runDesk(log, TicketQueue.SLOTS);
        check(rep.served.equals(List.of("T101", "T102", "T103", "T104", "T105", "T106", "T108")), "served order");
        check(rep.rejected.equals(List.of("T107")) && rep.idleServes == 1, "rejected and idle");
        check(rep.totalWait == 66 && String.format("%.1f", rep.avgWait()).equals("9.4"), "waits");
        check(rep.finalHead == 1 && rep.finalTail == 1, "final head and tail");
        System.out.println("All " + passed + " checks passed.");
    }
}
