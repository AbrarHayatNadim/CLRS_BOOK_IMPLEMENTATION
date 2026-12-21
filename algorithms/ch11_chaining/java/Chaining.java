import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.StringJoiner;

/**
 * Hashing with chaining (CLRS 4th ed., Section 11.2): a bank's customer directory keyed by email.
 * Each slot heads a doubly linked list; insert at the head in O(1), search in Theta(1 + alpha) expected,
 * delete in O(1) given the element. Keys: radix-128 string value mod 2^31 - 1, then h(k) = k mod m.
 *
 * Run: javac Chaining.java && java Chaining ../data/customers.csv
 */
public final class Chaining {
    public static final long P31 = 2_147_483_647L;

    /** Radix-128 interpretation of an ASCII string, reduced mod 2^31 - 1 at each step (CLRS 11.3). */
    public static long stringKey(String s) {
        long k = 0;
        for (byte c : s.getBytes(StandardCharsets.US_ASCII)) k = (k * 128 + (c & 0xFF)) % P31;
        return k;
    }

    public static final class Node {
        final String key; Object value; Node prev, next;
        Node(String key, Object value) { this.key = key; this.value = value; }
        public String key() { return key; }
        public Object value() { return value; }
    }

    public record Op(String op, String email, String customerId) { }

    public static final class Summary { public int added, hits, misses, deleted, deleteMissing; }

    public static final class Table {
        final int m;
        final Node[] t;
        int n;
        public long comparisons;

        public Table(int m) {
            if (m < 1) throw new IllegalArgumentException("m must be positive");
            this.m = m; this.t = new Node[m];
        }

        /** Division method: h(k) = k mod m. */
        public int h(String key) { return (int) Math.floorMod(stringKey(key), (long) m); }

        public int size() { return n; }
        public double loadFactor() { return (double) n / m; }

        /** CLRS: CHAINED-HASH-INSERT(T, x) -- head of list T[h(x.key)]. Assumes the key is absent. */
        public Node insert(String key, Object value) {
            int j = h(key);
            Node x = new Node(key, value);
            x.next = t[j];
            if (t[j] != null) t[j].prev = x;
            t[j] = x;
            n++;
            return x;
        }

        /** CLRS: CHAINED-HASH-SEARCH(T, k). */
        public Node search(String key) {
            for (Node x = t[h(key)]; x != null; x = x.next) {
                comparisons++;
                if (x.key.equals(key)) return x;
            }
            return null;
        }

        /** CLRS: CHAINED-HASH-DELETE(T, x) -- O(1) unlink. */
        public void deleteNode(Node x) {
            int j = h(x.key);
            if (x.prev != null) x.prev.next = x.next; else t[j] = x.next;
            if (x.next != null) x.next.prev = x.prev;
            x.prev = x.next = null;
            n--;
        }

        public void put(String key, Object value) {
            Node x = search(key);
            if (x == null) insert(key, value); else x.value = value;
        }

        public boolean delete(String key) {
            Node x = search(key);
            if (x == null) return false;
            deleteNode(x);
            return true;
        }

        public Object get(String key) { Node x = search(key); return x == null ? null : x.value; }

        public List<Node> chain(int j) {
            List<Node> out = new ArrayList<>();
            for (Node x = t[j]; x != null; x = x.next) out.add(x);
            return out;
        }
    }

    private Chaining() { }

    public static Summary run(List<Op> ops, Table t) {
        Summary s = new Summary();
        for (Op o : ops) {
            switch (o.op()) {
                case "add" -> { t.insert(o.email(), o.customerId()); s.added++; }
                case "find" -> { if (t.search(o.email()) == null) s.misses++; else s.hits++; }
                case "delete" -> { if (t.delete(o.email())) s.deleted++; else s.deleteMissing++; }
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
            out.add(new Op(f[0], f[1], f[2]));
        }
        return out;
    }

    public static void main(String[] args) throws IOException {
        List<Op> ops = load(Path.of(args.length > 0 ? args[0] : "../data/customers.csv"));
        Table t = new Table(7);
        Summary s = run(ops, t);
        StringJoiner sj = new StringJoiner(" ");
        for (int j = 0; j < t.m; j++) sj.add(String.valueOf(t.chain(j).size()));
        System.out.println("Chain lengths: " + sj);
        System.out.println("Customers: " + t.size() + "  Slots: " + t.m + "  Load factor: "
                + String.format(Locale.ROOT, "%.2f", t.loadFactor()));
        System.out.println("Added: " + s.added + "  Find hits: " + s.hits + "  Find misses: " + s.misses + "  Deleted: "
                + s.deleted + "  Delete-missing: " + s.deleteMissing + "  Key comparisons: " + t.comparisons);
    }
}
