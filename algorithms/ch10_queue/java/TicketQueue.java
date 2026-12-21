import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

/**
 * Queue (CLRS 4th ed., Section 10.1.3): circular array Q[1..n] with head and tail,
 * holding at most n - 1 items. Replays a bank support desk's log, first come, first served.
 *
 * Run: javac TicketQueue.java && java TicketQueue ../data/desk_log.csv
 */
public final class TicketQueue {
    public static final class QueueOverflow extends RuntimeException { QueueOverflow() { super("overflow"); } }
    public static final class QueueUnderflow extends RuntimeException { QueueUnderflow() { super("underflow"); } }

    /** Circular array queue, as in CLRS Figure 10.2. */
    public static final class Queue<T> {
        private final Object[] q;
        public int head = 0, tail = 0;                       // CLRS Q.head, Q.tail (0-based)

        public Queue(int n) {
            if (n < 2) throw new IllegalArgumentException("need at least 2 slots");
            q = new Object[n];
        }
        public boolean queueEmpty() { return head == tail; }
        public boolean queueFull() { return head == (tail + 1) % q.length; }
        public int size() { return Math.floorMod(tail - head, q.length); }

        public void enqueue(T x) {                           // CLRS ENQUEUE
            if (queueFull()) throw new QueueOverflow();
            q[tail] = x;
            tail = tail == q.length - 1 ? 0 : tail + 1;      // wrap around
        }
        @SuppressWarnings("unchecked")
        public T dequeue() {                                 // CLRS DEQUEUE
            if (queueEmpty()) throw new QueueUnderflow();
            T x = (T) q[head];
            q[head] = null;
            head = head == q.length - 1 ? 0 : head + 1;      // wrap around
            return x;
        }
    }

    public record Row(String time, String op, String ticket) { }

    private record Waiting(String ticket, int arrived) { }

    public static final class Report {
        public final List<String> served = new ArrayList<>(), rejected = new ArrayList<>();
        public int idleServes = 0, totalWait = 0, finalHead, finalTail;
        public double avgWait() { return served.isEmpty() ? 0 : (double) totalWait / served.size(); }
    }

    public static final int SLOTS = 6;

    private TicketQueue() { }

    static int minutes(String hhmm) {
        String[] p = hhmm.split(":");
        return Integer.parseInt(p[0]) * 60 + Integer.parseInt(p[1]);
    }

    public static Report runDesk(List<Row> log, int slots) {
        Queue<Waiting> q = new Queue<>(slots);
        Report rep = new Report();
        for (Row r : log) {
            if (r.op().equals("arrive")) {
                try { q.enqueue(new Waiting(r.ticket(), minutes(r.time()))); }
                catch (QueueOverflow e) { rep.rejected.add(r.ticket()); }
            } else {
                try {
                    Waiting w = q.dequeue();
                    rep.served.add(w.ticket());
                    rep.totalWait += minutes(r.time()) - w.arrived();
                } catch (QueueUnderflow e) { rep.idleServes++; }
            }
        }
        rep.finalHead = q.head;
        rep.finalTail = q.tail;
        return rep;
    }

    static List<Row> load(Path csv) throws IOException {
        List<Row> out = new ArrayList<>();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",", -1);
            out.add(new Row(f[0], f[1], f[2]));
        }
        return out;
    }

    public static void main(String[] args) throws IOException {
        List<Row> log = load(Path.of(args.length > 0 ? args[0] : "../data/desk_log.csv"));
        Report rep = runDesk(log, SLOTS);
        System.out.println("Served (FIFO): " + String.join(", ", rep.served));
        System.out.println("Rejected (queue full): " + (rep.rejected.isEmpty() ? "none" : String.join(", ", rep.rejected)));
        System.out.println("Serve calls on an empty queue: " + rep.idleServes);
        System.out.printf("Average wait: %.1f min  Final head=%d tail=%d (0-based, %d slots)%n", rep.avgWait(), rep.finalHead, rep.finalTail, SLOTS);
    }
}
