import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.StringJoiner;

/**
 * Direct-address table (CLRS 4th ed., Section 11.1): seat bookings on a 12-seat express bus,
 * looked up by seat number. One slot per possible key, so SEARCH, INSERT and DELETE are Theta(1).
 *
 * Run: javac DirectAddress.java && java DirectAddress ../data/bookings.csv
 */
public final class DirectAddress {
    public record Booking(int seat, String ref) { }

    public record Op(String op, int seat, String ref) { }

    public static final class Summary { public int booked, rejected, cancelled, cancelEmpty, hits, misses; }

    /** Keys lo..hi; slot k - lo holds the element with key k, or null (NIL). */
    public static final class Table {
        final int lo, hi;
        final Booking[] t;
        public long accesses;

        public Table(int lo, int hi) {
            if (hi < lo) throw new IllegalArgumentException("empty universe");
            this.lo = lo; this.hi = hi; this.t = new Booking[hi - lo + 1];
        }

        private int slot(int k) {
            if (k < lo || k > hi) throw new IllegalArgumentException("key " + k + " outside universe");
            return k - lo;
        }

        /** CLRS: DIRECT-ADDRESS-SEARCH(T, k). */
        public Booking search(int k) { int q = slot(k); accesses++; return t[q]; }

        /** CLRS: DIRECT-ADDRESS-INSERT(T, x). */
        public void insert(Booking x) { int q = slot(x.seat()); t[q] = x; accesses++; }

        /** CLRS: DIRECT-ADDRESS-DELETE(T, x). No-op on an empty slot. */
        public void delete(int k) { int q = slot(k); t[q] = null; accesses++; }

        public List<Booking> items() {
            List<Booking> out = new ArrayList<>();
            for (Booking b : t) if (b != null) out.add(b);
            return out;
        }
    }

    private DirectAddress() { }

    public static Summary run(List<Op> ops, Table table) {
        Summary s = new Summary();
        for (Op o : ops) {
            switch (o.op()) {
                case "book" -> {
                    if (table.search(o.seat()) != null) s.rejected++;
                    else { table.insert(new Booking(o.seat(), o.ref())); s.booked++; }
                }
                case "cancel" -> {
                    if (table.search(o.seat()) == null) s.cancelEmpty++;
                    else { table.delete(o.seat()); s.cancelled++; }
                }
                case "find" -> { if (table.search(o.seat()) == null) s.misses++; else s.hits++; }
                default -> throw new IllegalArgumentException(o.op());
            }
        }
        return s;
    }

    static List<Op> load(Path csv) throws IOException {
        List<Op> out = new ArrayList<>();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",", -1);
            out.add(new Op(f[0], Integer.parseInt(f[1]), f[2]));
        }
        return out;
    }

    public static void main(String[] args) throws IOException {
        List<Op> ops = load(Path.of(args.length > 0 ? args[0] : "../data/bookings.csv"));
        Table t = new Table(1, 12);
        Summary s = run(ops, t);
        StringJoiner sj = new StringJoiner(", ");
        for (Booking b : t.items()) sj.add(b.seat() + "=" + b.ref());
        System.out.println("Occupied seats: " + sj);
        System.out.println("Booked: " + s.booked + "  Rejected: " + s.rejected + "  Cancelled: " + s.cancelled
                + "  Cancel-empty: " + s.cancelEmpty + "  Find hits: " + s.hits + "  Find misses: " + s.misses);
        System.out.println("Operations: " + ops.size() + "  Slot accesses: " + t.accesses);
    }
}
