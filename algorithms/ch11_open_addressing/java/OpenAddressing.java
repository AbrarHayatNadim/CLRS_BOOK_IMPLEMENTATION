import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.StringJoiner;

/**
 * Open addressing with double hashing (CLRS 4th ed., Section 11.4): a compiler's symbol table for a
 * small payroll script. h(k, i) = (h1(k) + i h2(k)) mod m, h1(k) = k mod 13, h2(k) = 1 + (k mod 11).
 * HASH-INSERT takes the first free slot, HASH-SEARCH stops at the key or at NIL, and deletion leaves a
 * DELETED tombstone so probe sequences stay intact.
 *
 * Run: javac OpenAddressing.java && java OpenAddressing ../data/symbols.csv
 */
public final class OpenAddressing {
    public static final long P31 = 2_147_483_647L;

    public static long stringKey(String s) {
        long k = 0;
        for (byte c : s.getBytes(StandardCharsets.US_ASCII)) k = (k * 128 + (c & 0xFF)) % P31;
        return k;
    }

    public record Entry(String key, Object value) { }

    /** Tombstone marker. */
    public static final Entry DELETED = new Entry("\u0000DELETED", null);

    public static final class TableOverflow extends RuntimeException {
        TableOverflow() { super("hash table overflow"); }
    }

    public record Op(String op, String name, String line) { }

    public static final class Table {
        final int m, m2;
        final Entry[] t;
        int n;
        public long probes;

        public Table(int m, int m2) {
            if (m < 1 || m2 < 1) throw new IllegalArgumentException("table sizes must be positive");
            this.m = m; this.m2 = m2; this.t = new Entry[m];
        }

        public int h1(String key) { return (int) Math.floorMod(stringKey(key), (long) m); }
        public int h2(String key) { return 1 + (int) Math.floorMod(stringKey(key), (long) m2); }

        /** Double hashing probe h(k, i). */
        public int probe(String key, int i) { return (int) Math.floorMod(h1(key) + (long) i * h2(key), (long) m); }

        /** CLRS: HASH-INSERT(T, k). Assumes the key is absent. */
        public int insert(String key, Object value) {
            for (int i = 0; i < m; i++) {
                int q = probe(key, i);
                probes++;
                if (t[q] == null || t[q] == DELETED) { t[q] = new Entry(key, value); n++; return q; }
            }
            throw new TableOverflow();
        }

        /** CLRS: HASH-SEARCH(T, k). Returns the slot or -1. */
        public int search(String key) {
            for (int i = 0; i < m; i++) {
                int q = probe(key, i);
                probes++;
                if (t[q] == null) return -1;
                if (t[q] != DELETED && t[q].key().equals(key)) return q;
            }
            return -1;
        }

        public boolean delete(String key) {
            int q = search(key);
            if (q < 0) return false;
            t[q] = DELETED;
            n--;
            return true;
        }

        public int put(String key, Object value) {
            int q = search(key);
            if (q >= 0) { t[q] = new Entry(key, value); return q; }
            return insert(key, value);
        }

        public Object get(String key) { int q = search(key); return q < 0 ? null : t[q].value(); }
        public int size() { return n; }
        public double loadFactor() { return (double) n / m; }
        public Entry slot(int q) { return t[q]; }
        public void clearSlot(int q) { t[q] = null; }
    }

    private OpenAddressing() { }

    public static List<String> run(List<Op> ops, Table t) {
        List<String> out = new ArrayList<>();
        for (Op o : ops) {
            long before = t.probes;
            String r;
            switch (o.op()) {
                case "insert" -> r = o.name() + "@" + t.insert(o.name(), Integer.parseInt(o.line()));
                case "search" -> { int q = t.search(o.name()); r = o.name() + "?" + (q < 0 ? "miss" : String.valueOf(q)); }
                case "delete" -> r = o.name() + "-" + (t.delete(o.name()) ? "ok" : "missing");
                default -> throw new IllegalArgumentException(o.op());
            }
            out.add(r + "(" + (t.probes - before) + ")");
        }
        return out;
    }

    static List<Op> load(Path csv) throws IOException {
        List<Op> out = new ArrayList<>();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",", -1);
            out.add(new Op(f[0], f[1], f[2]));
        }
        return out;
    }

    public static void main(String[] args) throws IOException {
        List<Op> ops = load(Path.of(args.length > 0 ? args[0] : "../data/symbols.csv"));
        Table t = new Table(13, 11);
        List<String> res = run(ops, t);
        System.out.println("Requests: " + String.join(" ", res));
        StringJoiner sj = new StringJoiner(" ");
        for (int q = 0; q < t.m; q++) { Entry e = t.slot(q); sj.add(e == null ? "." : e == DELETED ? "D" : e.key()); }
        System.out.println("Table: " + sj);
        System.out.println("Symbols: " + t.size() + "  Slots: " + t.m + "  Load factor: "
                + String.format(Locale.ROOT, "%.2f", t.loadFactor()) + "  Total probes: " + t.probes);
    }
}
