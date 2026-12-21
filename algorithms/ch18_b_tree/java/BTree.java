import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

/**
 * B-tree (CLRS 4th ed., Chapter 18): a core-banking index on account numbers whose nodes are
 * disk pages. B-TREE-CREATE, B-TREE-SEARCH, B-TREE-SPLIT-CHILD, B-TREE-INSERT (with
 * B-TREE-SPLIT-ROOT) and B-TREE-INSERT-NONFULL; single-pass insertion splits full nodes on the way down.
 * DISK-READ / DISK-WRITE are counted, not performed.
 *
 * Run: javac BTree.java && java BTree ../data/accounts.csv
 */
public final class BTree {
    public static final class Node {
        boolean leaf = true;
        final List<Integer> keys = new ArrayList<>();
        final List<Node> c = new ArrayList<>();
        int n() { return keys.size(); }
    }

    final int t;
    Node root;
    int diskReads, diskWrites, splits, lastVisits;

    /** CLRS B-TREE-CREATE(T). */
    public BTree(int t) {
        if (t < 2) throw new IllegalArgumentException("minimum degree t must be >= 2");
        this.t = t;
        root = new Node();
        diskWrites++;
    }

    /** CLRS B-TREE-SEARCH(x, k): the node holding k, or null. */
    public Node search(int k) {
        Node x = root;
        lastVisits = 0;
        while (true) {
            lastVisits++;
            int i = 0;
            while (i < x.n() && k > x.keys.get(i)) i++;
            if (i < x.n() && k == x.keys.get(i)) return x;
            if (x.leaf) return null;
            x = x.c.get(i);
            diskReads++;                                 // DISK-READ(x.c_i)
        }
    }

    /** CLRS B-TREE-SPLIT-CHILD(x, i): x.c_i is full; its median key moves up into x. */
    void splitChild(Node x, int i) {
        Node y = x.c.get(i), z = new Node();
        z.leaf = y.leaf;
        int median = y.keys.get(t - 1);
        z.keys.addAll(y.keys.subList(t, 2 * t - 1));     // largest t-1 keys
        if (!y.leaf) {
            z.c.addAll(y.c.subList(t, 2 * t));            // and their t children
            y.c.subList(t, 2 * t).clear();
        }
        y.keys.subList(t - 1, 2 * t - 1).clear();         // y keeps the smallest t-1 keys
        x.c.add(i + 1, z);
        x.keys.add(i, median);
        splits++;
        diskWrites += 3;                                   // DISK-WRITE(y), (z), (x)
    }

    /** CLRS B-TREE-INSERT(T, k). */
    public void insert(int k) {
        Node r = root;
        if (r.n() == 2 * t - 1) {                          // B-TREE-SPLIT-ROOT
            Node s = new Node();
            s.leaf = false;
            s.c.add(r);
            root = s;
            splitChild(s, 0);
            insertNonfull(s, k);
        } else {
            insertNonfull(r, k);
        }
    }

    /** CLRS B-TREE-INSERT-NONFULL(x, k). */
    void insertNonfull(Node x, int k) {
        while (true) {
            int i = x.n() - 1;
            if (x.leaf) {
                while (i >= 0 && k < x.keys.get(i)) i--;
                x.keys.add(i + 1, k);
                diskWrites++;
                return;
            }
            while (i >= 0 && k < x.keys.get(i)) i--;
            i++;
            diskReads++;                                   // DISK-READ(x.c_i)
            if (x.c.get(i).n() == 2 * t - 1) {
                splitChild(x, i);
                if (k > x.keys.get(i)) i++;
            }
            x = x.c.get(i);
        }
    }

    public List<Integer> inorder() { List<Integer> out = new ArrayList<>(); inorder(root, out); return out; }
    private void inorder(Node x, List<Integer> out) {
        for (int i = 0; i < x.n(); i++) {
            if (!x.leaf) inorder(x.c.get(i), out);
            out.add(x.keys.get(i));
        }
        if (!x.leaf) inorder(x.c.get(x.n()), out);
    }

    public int height() { int h = 0; for (Node x = root; !x.leaf; x = x.c.get(0)) h++; return h; }

    public List<List<Node>> levels() {
        List<List<Node>> out = new ArrayList<>();
        List<Node> cur = List.of(root);
        while (!cur.isEmpty()) {
            out.add(cur);
            List<Node> nxt = new ArrayList<>();
            for (Node x : cur) nxt.addAll(x.c);
            cur = nxt;
        }
        return out;
    }

    /** Rows {op, account}. */
    static List<String[]> load(Path csv) throws IOException {
        List<String[]> out = new ArrayList<>();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",", -1);
            out.add(new String[] { f[0], f[1] });
        }
        return out;
    }

    public static final int T = 2;

    public static void main(String[] args) throws IOException {
        List<String[]> rows = load(Path.of(args.length > 0 ? args[0] : "../data/accounts.csv"));
        BTree tree = new BTree(T);
        for (String[] r : rows) if (r[0].equals("insert")) tree.insert(Integer.parseInt(r[1]));
        int nodes = tree.levels().stream().mapToInt(List::size).sum();
        System.out.println("Inserted: " + tree.inorder().size() + "  t = " + T + "  Height: " + tree.height()
                + "  Nodes: " + nodes + "  Splits: " + tree.splits + "  Disk reads: " + tree.diskReads
                + "  Disk writes: " + tree.diskWrites);
        System.out.println("Root: " + tree.root.keys);
        for (String[] r : rows) {
            if (!r[0].equals("search")) continue;
            Node hit = tree.search(Integer.parseInt(r[1]));
            System.out.println("Search " + r[1] + ": " + (hit != null ? "found" : "not found") + ", "
                    + tree.lastVisits + " nodes visited");
        }
    }
}
