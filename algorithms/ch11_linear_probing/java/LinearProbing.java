import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.StringJoiner;

/**
 * Linear probing with deletion (CLRS 4th ed., Section 11.5.1): a payment gateway's cache of recent
 * transaction IDs. h(k, i) = (h1(k) + i) mod m with h1(k) = k mod m. LINEAR-PROBING-HASH-DELETE empties a
 * slot and moves later keys of the run back into the hole when g(k', q) < g(k', q'), so no DELETED
 * markers are needed.
 *
 * Run: javac LinearProbing.java && java LinearProbing ../data/payments.csv
 */
public final class LinearProbing {
    public record Entry(long key, Object value) { }

    public record Op(String op, long key, String status) { }

    public static final class TableOverflow extends RuntimeException {
        TableOverflow() { super("hash table overflow"); }
    }

    public static final class Table {
        final int m;
        final Entry[] t;
        int n;
        public long probes, moves;

        public Table(int m) {
            if (m < 1) throw new IllegalArgumentException("m must be positive");
            this.m = m; this.t = new Entry[m];
        }

        public int h1(long k) { return (int) Math.floorMod(k, (long) m); }

        /** g(k, q) = (q - h1(k)) mod m: the probe number at which k reaches slot q. */
        public int g(long k, int q) { return Math.floorMod(q - h1(k), m); }

        /** CLRS: HASH-INSERT with linear probing. Assumes k is absent. */
        public int insert(long k, Object value) {
            for (int i = 0; i < m; i++) {
                int q = (h1(k) + i) % m;
                probes++;
                if (t[q] == null) { t[q] = new Entry(k, value); n++; return q; }
            }
            throw new TableOverflow();
        }

        /** CLRS: HASH-SEARCH with linear probing. Returns the slot or -1. */
        public int search(long k) {
            for (int i = 0; i < m; i++) {
                int q = (h1(k) + i) % m;
                probes++;
                if (t[q] == null) return -1;
                if (t[q].key() == k) return q;
            }
            return -1;
        }

        /** CLRS: LINEAR-PROBING-HASH-DELETE(T, q). */
        public void deleteSlot(int q) {
            while (true) {
                t[q] = null;                                  // make slot q empty
                int qq = q;
                long kk;
                do {
                    qq = (qq + 1) % m;
                    if (t[qq] == null) return;                // empty slot: done
                    kk = t[qq].key();
                } while (!(g(kk, q) < g(kk, qq)));            // until hole q was probed before q'
                t[q] = t[qq];                                 // move k' into slot q
                moves++;
                q = qq;                                       // free up slot q'
            }
        }

        public boolean delete(long k) {
            int q = search(k);
            if (q < 0) return false;
            n--;
            deleteSlot(q);
            return true;
        }

        public int put(long k, Object v) {
            int q = search(k);
            if (q >= 0) { t[q] = new Entry(k, v); return q; }
            return insert(k, v);
        }

        public Object get(long k) { int q = search(k); return q < 0 ? null : t[q].value(); }
        public int size() { return n; }
        public double loadFactor() { return (double) n / m; }
        public Entry slot(int q) { return t[q]; }
    }

    private LinearProbing() { }

    public static List<String> run(List<Op> ops, Table t) {
        List<String> out = new ArrayList<>();
        for (Op o : ops) {
            long p0 = t.probes;
            String r;
            switch (o.op()) {
                case "insert" -> r = "+" + o.key() + "@" + t.insert(o.key(), o.status());
                case "search" -> { int q = t.search(o.key()); r = "?" + o.key() + ":" + (q < 0 ? "miss" : String.valueOf(q)); }
                case "delete" -> r = "-" + o.key() + ":" + (t.delete(o.key()) ? "ok" : "missing");
                default -> throw new IllegalArgumentException(o.op());
            }
            out.add(r + "(" + (t.probes - p0) + ")");
        }
        return out;
    }

    static List<Op> load(Path csv) throws IOException {
        List<Op> out = new ArrayList<>();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",", -1);
            out.add(new Op(f[0], Long.parseLong(f[1]), f[2]));
        }
        return out;
    }

    public static void main(String[] args) throws IOException {
        List<Op> ops = load(Path.of(args.length > 0 ? args[0] : "../data/payments.csv"));
        Table t = new Table(11);
        List<String> res = run(ops, t);
        System.out.println("Requests: " + String.join(" ", res));
        StringJoiner sj = new StringJoiner(" ");
        for (int q = 0; q < t.m; q++) sj.add(t.slot(q) == null ? "." : String.valueOf(t.slot(q).key()));
        System.out.println("Table: " + sj);
        System.out.println("Cached: " + t.size() + "  Slots: " + t.m + "  Load factor: "
                + String.format(Locale.ROOT, "%.2f", t.loadFactor()) + "  Probes: " + t.probes + "  Keys moved by deletes: " + t.moves);
    }
}
