import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * Order-statistic tree (CLRS 4th ed., Section 17.1): a live leaderboard for a university trading challenge.
 * A red-black tree whose nodes store subtree sizes; OS-SELECT and OS-RANK run in O(lg n).
 * Keys order teams best first: higher return, then team name.
 *
 * Run: javac OrderStatisticTree.java && java OrderStatisticTree ../data/leaderboard.csv
 */
public final class OrderStatisticTree {
    static final boolean RED = true, BLACK = false;

    /** Leaderboard key: the i-th smallest key is the i-th best team. */
    public record Entry(int returnBp, String team) implements Comparable<Entry> {
        public int compareTo(Entry o) {
            int c = Integer.compare(o.returnBp, returnBp);           // higher return first
            return c != 0 ? c : team.compareTo(o.team);
        }
    }

    public static final class Node {
        public Entry key; public boolean color; public int size; public Node left, right, p;
        Node(Entry key, boolean color, Node nil, int size) { this.key = key; this.color = color; this.size = size; left = right = p = nil; }
    }

    public final Node nil;
    public Node root;
    public int rotations;

    public OrderStatisticTree() {
        nil = new Node(null, BLACK, null, 0);                        // T.nil.size = 0
        nil.left = nil.right = nil.p = nil;
        root = nil;
    }

    /** CLRS: OS-SELECT(x, i). */
    public Node osSelect(Node x, int i) {
        if (i < 1 || i > x.size) throw new IndexOutOfBoundsException(i);
        int r = x.left.size + 1;
        if (i == r) return x;
        return i < r ? osSelect(x.left, i) : osSelect(x.right, i - r);
    }

    /** CLRS: OS-RANK(T, x). */
    public int osRank(Node x) {
        int r = x.left.size + 1;
        Node y = x;
        while (y != root) {
            if (y == y.p.right) r += y.p.left.size + 1;
            y = y.p;
        }
        return r;
    }

    void leftRotate(Node x) {
        Node y = x.right;
        x.right = y.left;
        if (y.left != nil) y.left.p = x;
        y.p = x.p;
        if (x.p == nil) root = y; else if (x == x.p.left) x.p.left = y; else x.p.right = y;
        y.left = x; x.p = y;
        y.size = x.size;                                              // CLRS 17.1: keep sizes
        x.size = x.left.size + x.right.size + 1;
        rotations++;
    }

    void rightRotate(Node x) {
        Node y = x.left;
        x.left = y.right;
        if (y.right != nil) y.right.p = x;
        y.p = x.p;
        if (x.p == nil) root = y; else if (x == x.p.right) x.p.right = y; else x.p.left = y;
        y.right = x; x.p = y;
        y.size = x.size;
        x.size = x.left.size + x.right.size + 1;
        rotations++;
    }

    /** RB-INSERT, incrementing size on the way down. */
    public Node insert(Entry key) {
        Node z = new Node(key, RED, nil, 1), x = root, y = nil;
        while (x != nil) { y = x; x.size++; x = z.key.compareTo(x.key) < 0 ? x.left : x.right; }
        z.p = y;
        if (y == nil) root = z; else if (z.key.compareTo(y.key) < 0) y.left = z; else y.right = z;
        while (z.p.color == RED) {                                    // RB-INSERT-FIXUP
            if (z.p == z.p.p.left) {
                Node u = z.p.p.right;
                if (u.color == RED) { z.p.color = BLACK; u.color = BLACK; z.p.p.color = RED; z = z.p.p; }
                else {
                    if (z == z.p.right) { z = z.p; leftRotate(z); }
                    z.p.color = BLACK; z.p.p.color = RED; rightRotate(z.p.p);
                }
            } else {
                Node u = z.p.p.left;
                if (u.color == RED) { z.p.color = BLACK; u.color = BLACK; z.p.p.color = RED; z = z.p.p; }
                else {
                    if (z == z.p.left) { z = z.p; rightRotate(z); }
                    z.p.color = BLACK; z.p.p.color = RED; leftRotate(z.p.p);
                }
            }
        }
        root.color = BLACK;
        return z;
    }

    void transplant(Node u, Node v) {
        if (u.p == nil) root = v; else if (u == u.p.left) u.p.left = v; else u.p.right = v;
        v.p = u.p;
    }

    /** RB-DELETE, fixing sizes on the path from x.p up, then RB-DELETE-FIXUP. */
    public void delete(Node z) {
        Node y = z, x;
        boolean yColor = z.color;
        if (z.left == nil) { x = z.right; transplant(z, z.right); }
        else if (z.right == nil) { x = z.left; transplant(z, z.left); }
        else {
            y = z.right;
            while (y.left != nil) y = y.left;
            yColor = y.color;
            x = y.right;
            if (y != z.right) { transplant(y, y.right); y.right = z.right; y.right.p = y; } else x.p = y;
            transplant(z, y);
            y.left = z.left; y.left.p = y; y.color = z.color;
        }
        for (Node w = x.p; w != nil; w = w.p) w.size = w.left.size + w.right.size + 1;
        if (yColor == BLACK) {
            while (x != root && x.color == BLACK) {                   // RB-DELETE-FIXUP
                if (x == x.p.left) {
                    Node w = x.p.right;
                    if (w.color == RED) { w.color = BLACK; x.p.color = RED; leftRotate(x.p); w = x.p.right; }
                    if (w.left.color == BLACK && w.right.color == BLACK) { w.color = RED; x = x.p; }
                    else {
                        if (w.right.color == BLACK) { w.left.color = BLACK; w.color = RED; rightRotate(w); w = x.p.right; }
                        w.color = x.p.color; x.p.color = BLACK; w.right.color = BLACK; leftRotate(x.p); x = root;
                    }
                } else {
                    Node w = x.p.left;
                    if (w.color == RED) { w.color = BLACK; x.p.color = RED; rightRotate(x.p); w = x.p.left; }
                    if (w.right.color == BLACK && w.left.color == BLACK) { w.color = RED; x = x.p; }
                    else {
                        if (w.left.color == BLACK) { w.right.color = BLACK; w.color = RED; leftRotate(w); w = x.p.left; }
                        w.color = x.p.color; x.p.color = BLACK; w.left.color = BLACK; rightRotate(x.p); x = root;
                    }
                }
            }
            x.color = BLACK;
        }
    }

    public Node search(Entry k) {
        Node x = root;
        while (x != nil) {
            int c = k.compareTo(x.key);
            if (c == 0) return x;
            x = c < 0 ? x.left : x.right;
        }
        return null;
    }

    public int height() { return height(root); }
    int height(Node x) { return x == nil ? -1 : 1 + Math.max(height(x.left), height(x.right)); }

    /** Checks sizes, BST order and red-black properties. Returns black-height or -1. */
    public int check() {
        if (root.color != BLACK || nil.size != 0) return -1;
        return check(root, null, null);
    }

    private int check(Node x, Entry lo, Entry hi) {
        if (x == nil) return 0;
        if ((lo != null && x.key.compareTo(lo) < 0) || (hi != null && x.key.compareTo(hi) > 0)) return -1;
        if (x.size != x.left.size + x.right.size + 1) return -1;
        if ((x.left != nil && x.left.p != x) || (x.right != nil && x.right.p != x)) return -1;
        if (x.color == RED && (x.left.color == RED || x.right.color == RED)) return -1;
        int a = check(x.left, lo, x.key), b = check(x.right, x.key, hi);
        return (a < 0 || b < 0 || a != b) ? -1 : a + (x.color == BLACK ? 1 : 0);
    }

    // ---------------------------------------------------------------- leaderboard
    static String pct(int bp) { return String.format(java.util.Locale.ROOT, "%+.2f%%", bp / 100.0); }

    public static final class Leaderboard {
        final OrderStatisticTree t = new OrderStatisticTree();
        final Map<String, Integer> score = new HashMap<>();

        void post(String team, int bp) {
            if (score.containsKey(team)) t.delete(t.search(new Entry(score.get(team), team)));
            score.put(team, bp);
            t.insert(new Entry(bp, team));
        }
        Entry kth(int k) { return t.osSelect(t.root, k).key; }
        int rank(String team) { return t.osRank(t.search(new Entry(score.get(team), team))); }
    }

    static List<String[]> load(Path csv) throws IOException {
        List<String[]> out = new ArrayList<>();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) if (!line.isBlank()) out.add(line.split(","));
        return out;
    }

    static List<String> run(List<String[]> events, Leaderboard lb) {
        for (String[] e : events) if (e[0].equals("join")) lb.post(e[1], Integer.parseInt(e[2]));
        int n = lb.t.root.size;
        Entry sixth = lb.kth(6);
        List<String> out = new ArrayList<>();
        out.add("Teams: " + n + "  Height: " + lb.t.height());
        out.add("6th place (last finals spot): " + sixth.team() + " " + pct(sixth.returnBp()));
        out.add("Rank of DU: " + lb.rank("DU") + " of " + n);
        for (String[] e : events) {
            if (!e[0].equals("update")) continue;
            int bp = Integer.parseInt(e[2]);
            lb.post(e[1], bp);
            out.add("After " + e[1] + " posts " + pct(bp) + ": rank of " + e[1] + " " + lb.rank(e[1]) + ", rank of DU "
                    + lb.rank("DU") + ", 6th place " + lb.kth(6).team());
        }
        out.add("Top 3: " + lb.kth(1).team() + ", " + lb.kth(2).team() + ", " + lb.kth(3).team() + "  Rotations: " + lb.t.rotations);
        return out;
    }

    public static void main(String[] args) throws IOException {
        List<String[]> events = load(Path.of(args.length > 0 ? args[0] : "../data/leaderboard.csv"));
        System.out.println(String.join("\n", run(events, new Leaderboard())));
    }
}
