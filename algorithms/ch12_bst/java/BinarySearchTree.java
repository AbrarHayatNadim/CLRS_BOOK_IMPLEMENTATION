import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

/**
 * Binary search tree (CLRS 4th ed., Chapter 12): an FX desk's rate board keyed by ISO currency code.
 * TREE-SEARCH, TREE-MINIMUM, TREE-SUCCESSOR, TREE-INSERT, TRANSPLANT and TREE-DELETE, each O(h).
 *
 * Run: javac BinarySearchTree.java && java BinarySearchTree ../data/fx_rates.csv
 */
public final class BinarySearchTree<K extends Comparable<K>, V> {
    public static final class Node<K, V> {
        public K key; public V value; public Node<K, V> left, right, p;
        Node(K key, V value) { this.key = key; this.value = value; }
    }

    public Node<K, V> root;
    public long comparisons;

    /** CLRS: ITERATIVE-TREE-SEARCH(x, k). */
    public Node<K, V> search(K k) {
        Node<K, V> x = root;
        while (x != null) {
            comparisons++;
            int c = k.compareTo(x.key);
            if (c == 0) return x;
            x = c < 0 ? x.left : x.right;
        }
        return null;
    }

    /** CLRS: TREE-MINIMUM(x). */
    public static <K, V> Node<K, V> minimum(Node<K, V> x) {
        if (x == null) return null;
        while (x.left != null) x = x.left;
        return x;
    }

    /** CLRS: TREE-MAXIMUM(x). */
    public static <K, V> Node<K, V> maximum(Node<K, V> x) {
        if (x == null) return null;
        while (x.right != null) x = x.right;
        return x;
    }

    /** CLRS: TREE-SUCCESSOR(x). */
    public static <K, V> Node<K, V> successor(Node<K, V> x) {
        if (x.right != null) return minimum(x.right);   // leftmost in right subtree
        Node<K, V> y = x.p;
        while (y != null && x == y.right) { x = y; y = y.p; } // climb until we come from a left child
        return y;
    }

    /** CLRS: TREE-PREDECESSOR(x). */
    public static <K, V> Node<K, V> predecessor(Node<K, V> x) {
        if (x.left != null) return maximum(x.left);
        Node<K, V> y = x.p;
        while (y != null && x == y.left) { x = y; y = y.p; }
        return y;
    }

    /** CLRS: TREE-INSERT(T, z). */
    public Node<K, V> insert(K key, V value) {
        Node<K, V> z = new Node<>(key, value), x = root, y = null;
        while (x != null) {
            y = x;
            comparisons++;
            x = z.key.compareTo(x.key) < 0 ? x.left : x.right;
        }
        z.p = y;
        if (y == null) root = z;
        else if (z.key.compareTo(y.key) < 0) y.left = z;
        else y.right = z;
        return z;
    }

    /** CLRS: TRANSPLANT(T, u, v). */
    void transplant(Node<K, V> u, Node<K, V> v) {
        if (u.p == null) root = v;
        else if (u == u.p.left) u.p.left = v;
        else u.p.right = v;
        if (v != null) v.p = u.p;
    }

    /** CLRS: TREE-DELETE(T, z). */
    public void delete(Node<K, V> z) {
        if (z.left == null) transplant(z, z.right);
        else if (z.right == null) transplant(z, z.left);
        else {
            Node<K, V> y = minimum(z.right);              // z's successor
            if (y != z.right) {
                transplant(y, y.right);
                y.right = z.right;
                y.right.p = y;
            }
            transplant(z, y);
            y.left = z.left;
            y.left.p = y;
        }
    }

    public List<K> keys() {
        List<K> out = new ArrayList<>();
        for (Node<K, V> x = minimum(root); x != null; x = successor(x)) out.add(x.key);
        return out;
    }

    public int height() { return height(root); }
    static int height(Node<?, ?> x) { return x == null ? -1 : 1 + Math.max(height(x.left), height(x.right)); }

    static List<String[]> load(Path csv) throws IOException {
        List<String[]> out = new ArrayList<>();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",");
            out.add(new String[] { f[0], f[2] });
        }
        return out;
    }

    static List<String> runDesk(List<String[]> rows) {
        BinarySearchTree<String, String> t = new BinarySearchTree<>();
        for (String[] r : rows) t.insert(r[0], r[1]);
        List<String> out = new ArrayList<>();
        out.add("Board (in order): " + String.join(" ", t.keys()));
        out.add("Height: " + t.height());
        for (String code : new String[] { "IDR", "CHF" }) {
            t.comparisons = 0;
            Node<String, String> n = t.search(code);
            out.add("Search " + code + ": " + (n != null ? n.value + " MYR" : "not quoted") + " (" + t.comparisons + " comparisons)");
        }
        out.add("First: " + minimum(t.root).key + "  Last: " + maximum(t.root).key);
        for (String code : new String[] { "EUR", "JPY" }) out.add("Successor of " + code + ": " + successor(t.search(code)).key);
        for (String code : new String[] { "JPY", "KRW" }) t.delete(t.search(code));
        out.add("After removing JPY and KRW: " + String.join(" ", t.keys()) + "  Height: " + t.height() + "  Root: " + t.root.key);
        return out;
    }

    public static void main(String[] args) throws IOException {
        List<String[]> rows = load(Path.of(args.length > 0 ? args[0] : "../data/fx_rates.csv"));
        System.out.println(String.join("\n", runDesk(rows)));
    }
}
