import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

/**
 * Doubly linked list with a sentinel (CLRS 4th ed., Section 10.2): LIST-SEARCH,
 * LIST-PREPEND, LIST-INSERT, LIST-DELETE. Used as the recency list of an LRU cache
 * of FX quotes in a remittance app.
 *
 * Run: javac LruList.java && java LruList ../data/quote_requests.csv
 */
public final class LruList {
    public static final class Node {
        public final String key;
        public double value;
        Node prev = this, next = this;
        Node(String key, double value) { this.key = key; this.value = value; }
    }

    /** Circular, doubly linked list with sentinel nil (CLRS Figure 10.4). */
    public static final class DList {
        public final Node nil = new Node(null, 0);
        public int size = 0;
        public long probes = 0;

        public Node listSearch(String k) {                    // CLRS LIST-SEARCH
            Node x = nil.next;
            while (x != nil && !x.key.equals(k)) { probes++; x = x.next; }
            if (x == nil) return null;
            probes++;
            return x;
        }
        public void listPrepend(Node x) {                     // CLRS LIST-PREPEND
            x.next = nil.next;
            nil.next.prev = x;
            nil.next = x;
            x.prev = nil;
            size++;
        }
        public void listInsert(Node x, Node y) {              // CLRS LIST-INSERT: x after y
            x.next = y.next;
            x.prev = y;
            y.next.prev = x;
            y.next = x;
            size++;
        }
        public void listDelete(Node x) {                      // CLRS LIST-DELETE
            if (x == nil) throw new IllegalArgumentException("cannot delete the sentinel");
            x.prev.next = x.next;
            x.next.prev = x.prev;
            x.prev = x.next = x;
            size--;
        }
        public List<String> keys() {
            List<String> out = new ArrayList<>();
            for (Node x = nil.next; x != nil; x = x.next) out.add(x.key);
            return out;
        }
        public List<String> keysBackward() {
            List<String> out = new ArrayList<>();
            for (Node x = nil.prev; x != nil; x = x.prev) out.add(x.key);
            return out;
        }
    }

    public static final class LRUCache {
        public final int capacity;
        public final DList list = new DList();
        public int hits = 0, misses = 0;
        public final List<String> evicted = new ArrayList<>();

        public LRUCache(int capacity) {
            if (capacity < 1) throw new IllegalArgumentException("capacity must be positive");
            this.capacity = capacity;
        }
        public double get(String key, double upstream) {
            Node x = list.listSearch(key);
            if (x != null) {                                  // hit: move to the front
                hits++;
                if (list.nil.next != x) { list.listDelete(x); list.listPrepend(x); }
                return x.value;
            }
            misses++;                                         // miss: evict LRU if full, then prepend
            if (list.size == capacity) {
                Node old = list.nil.prev;
                list.listDelete(old);
                evicted.add(old.key);
            }
            list.listPrepend(new Node(key, upstream));
            return upstream;
        }
    }

    public record Request(String time, String pair, double upstreamRate) { }

    public static final int CAPACITY = 4;

    private LruList() { }

    static List<Request> load(Path csv) throws IOException {
        List<Request> out = new ArrayList<>();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",");
            out.add(new Request(f[0], f[1], Double.parseDouble(f[2])));
        }
        return out;
    }

    public static LRUCache replay(List<Request> rows, int capacity) {
        LRUCache c = new LRUCache(capacity);
        for (Request r : rows) c.get(r.pair(), r.upstreamRate());
        return c;
    }

    public static void main(String[] args) throws IOException {
        LRUCache c = replay(load(Path.of(args.length > 0 ? args[0] : "../data/quote_requests.csv")), CAPACITY);
        System.out.println("Hits: " + c.hits + "  Misses: " + c.misses + "  Evictions: " + c.evicted.size()
                + " (" + String.join(", ", c.evicted) + ")");
        System.out.println("Most to least recent: " + String.join(", ", c.list.keys()));
        System.out.println("Search probes: " + c.list.probes);
    }
}
