import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

/**
 * Interval tree (CLRS 4th ed., Section 17.3): find meetings that clash with a requested time slot.
 * A red-black tree keyed on low endpoints; each node stores max, the largest high endpoint in its subtree.
 * INTERVAL-SEARCH runs in O(lg n). Intervals are closed, as in CLRS.
 *
 * Run: javac IntervalTree.java && java IntervalTree ../data/bookings.csv
 */
public final class IntervalTree {
    static final boolean RED = true, BLACK = false;

    public record Interval(int low, int high, String name) {
        boolean overlaps(Interval o) { return low <= o.high && o.low <= high; }
    }

    public static final class Node {
        public Interval in; public int key, max; public boolean color; public Node left, right, p;
        Node(Interval in, boolean color, Node nil) {
            this.in = in; this.color = color; left = right = p = nil;
            key = in == null ? 0 : in.low; max = in == null ? Integer.MIN_VALUE : in.high;
        }
    }

    public final Node nil;
    public Node root;
    public int visited;

    public IntervalTree() {
        nil = new Node(null, BLACK, null);                 // T.nil.max = -infinity
        nil.left = nil.right = nil.p = nil;
        root = nil;
    }

    private void fix(Node x) { x.max = Math.max(x.in.high, Math.max(x.left.max, x.right.max)); }

    /** CLRS: INTERVAL-SEARCH(T, i). */
    public Node intervalSearch(Interval i) {
        Node x = root;
        visited = 0;
        while (x != nil && !i.overlaps(x.in)) {
            visited++;
            x = (x.left != nil && x.left.max >= i.low) ? x.left : x.right;
        }
        if (x != nil) { visited++; return x; }
        return null;
    }

    /** All overlapping intervals in low-endpoint order (CLRS Exercise 17.3-4 idea). */
    public List<Interval> intervalSearchAll(Interval i) { List<Interval> out = new ArrayList<>(); all(root, i, out); return out; }

    private void all(Node x, Interval i, List<Interval> out) {
        if (x == nil || x.max < i.low) return;
        all(x.left, i, out);
        if (i.overlaps(x.in)) out.add(x.in);
        if (x.in.low <= i.high) all(x.right, i, out);
    }

    void leftRotate(Node x) {
        Node y = x.right;
        x.right = y.left;
        if (y.left != nil) y.left.p = x;
        y.p = x.p;
        if (x.p == nil) root = y; else if (x == x.p.left) x.p.left = y; else x.p.right = y;
        y.left = x; x.p = y;
        y.max = x.max;                                      // y heads x's old subtree
        fix(x);
    }

    void rightRotate(Node x) {
        Node y = x.left;
        x.left = y.right;
        if (y.right != nil) y.right.p = x;
        y.p = x.p;
        if (x.p == nil) root = y; else if (x == x.p.right) x.p.right = y; else x.p.left = y;
        y.right = x; x.p = y;
        y.max = x.max;
        fix(x);
    }

    /** INTERVAL-INSERT: RB-INSERT on low endpoint, raising max on the way down. */
    public Node insert(Interval in) {
        Node z = new Node(in, RED, nil), x = root, y = nil;
        while (x != nil) { y = x; x.max = Math.max(x.max, in.high); x = z.key < x.key ? x.left : x.right; }
        z.p = y;
        if (y == nil) root = z; else if (z.key < y.key) y.left = z; else y.right = z;
        Node ret = z;
        while (z.p.color == RED) {                          // RB-INSERT-FIXUP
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
        return ret;
    }

    void transplant(Node u, Node v) {
        if (u.p == nil) root = v; else if (u == u.p.left) u.p.left = v; else u.p.right = v;
        v.p = u.p;
    }

    /** INTERVAL-DELETE: RB-DELETE, recomputing max from x.p to the root, then RB-DELETE-FIXUP. */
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
        for (Node w = x.p; w != nil; w = w.p) fix(w);
        if (yColor == BLACK) {
            while (x != root && x.color == BLACK) {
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

    /** Exact node holding in (equal lows may sit on either side after rotations). */
    public Node find(Interval in) { return find(root, in); }

    private Node find(Node x, Interval in) {
        while (x != nil) {
            if (x.in.equals(in)) return x;
            if (in.low == x.key) { Node h = find(x.left, in); if (h != null) return h; x = x.right; }
            else x = in.low < x.key ? x.left : x.right;
        }
        return null;
    }

    public int height() { return height(root); }
    int height(Node x) { return x == nil ? -1 : 1 + Math.max(height(x.left), height(x.right)); }

    /** Checks red-black properties, BST order and max fields. Returns black-height or -1. */
    public int check() {
        if (root.color != BLACK || nil.max != Integer.MIN_VALUE) return -1;
        return check(root, Integer.MIN_VALUE, Integer.MAX_VALUE);
    }

    private int check(Node x, int lo, int hi) {
        if (x == nil) return 0;
        if (x.key < lo || x.key > hi) return -1;
        if (x.max != Math.max(x.in.high, Math.max(x.left.max, x.right.max))) return -1;
        if ((x.left != nil && x.left.p != x) || (x.right != nil && x.right.p != x)) return -1;
        if (x.color == RED && (x.left.color == RED || x.right.color == RED)) return -1;
        int a = check(x.left, lo, x.key), b = check(x.right, x.key, hi);
        return (a < 0 || b < 0 || a != b) ? -1 : a + (x.color == BLACK ? 1 : 0);
    }

    // ---------------------------------------------------------------- meeting rooms
    static int toMin(String s) { String[] f = s.split(":"); return Integer.parseInt(f[0]) * 60 + Integer.parseInt(f[1]); }
    static String hhmm(int m) { return String.format("%02d:%02d", m / 60, m % 60); }
    static String span(Interval i) { return hhmm(i.low()) + "-" + hhmm(i.high()); }

    static final Interval MAINTENANCE = new Interval(toMin("12:50"), toMin("13:10"), "IT maintenance");
    static final Interval FREE_SLOT = new Interval(toMin("13:20"), toMin("13:50"), "Ad-hoc call");
    static final Interval FIRE_DRILL = new Interval(toMin("10:20"), toMin("10:40"), "Fire drill");

    static List<Interval> load(Path csv) throws IOException {
        List<Interval> out = new ArrayList<>();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",");
            out.add(new Interval(toMin(f[1]), toMin(f[2]), f[0]));
        }
        return out;
    }

    static List<String> run(List<Interval> bookings, IntervalTree t) {
        for (Interval b : bookings) t.insert(b);
        List<String> out = new ArrayList<>();
        out.add("Bookings: " + bookings.size() + "  Height: " + t.height() + "  Root max: " + hhmm(t.root.max));
        for (Interval q : new Interval[] { MAINTENANCE, FREE_SLOT }) {
            Node hit = t.intervalSearch(q);
            out.add(q.name() + " " + span(q) + ": " + (hit != null ? "clashes with " + hit.in.name() + " " + span(hit.in) : "free")
                    + " (visited " + t.visited + " nodes)");
        }
        StringBuilder sb = new StringBuilder();
        for (Interval b : t.intervalSearchAll(FIRE_DRILL)) sb.append(sb.length() > 0 ? ", " : "").append(b.name()).append(" ").append(span(b));
        out.add(FIRE_DRILL.name() + " " + span(FIRE_DRILL) + " affects: " + sb);
        Interval lunch = null;
        for (Interval b : bookings) if (b.name().equals("Lunch & learn")) lunch = b;
        t.delete(t.find(lunch));
        Node hit = t.intervalSearch(MAINTENANCE);
        out.add("After cancelling " + lunch.name() + ": " + MAINTENANCE.name() + " " + span(MAINTENANCE) + " "
                + (hit != null ? "clashes with " + hit.in.name() : "free") + " (visited " + t.visited + " nodes)");
        return out;
    }

    public static void main(String[] args) throws IOException {
        List<Interval> b = load(Path.of(args.length > 0 ? args[0] : "../data/bookings.csv"));
        System.out.println(String.join("\n", run(b, new IntervalTree())));
    }
}
