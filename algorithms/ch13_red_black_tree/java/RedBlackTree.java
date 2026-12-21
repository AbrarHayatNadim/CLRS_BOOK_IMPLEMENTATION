import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.List;

/**
 * Red-black tree (CLRS 4th ed., Chapter 13): the bid side of an order book, one node per price level (sen).
 * RB-INSERT / RB-INSERT-FIXUP, RB-DELETE / RB-DELETE-FIXUP with rotations; height at most 2 lg(n + 1).
 *
 * Run: javac RedBlackTree.java && java RedBlackTree ../data/bid_book.csv
 */
public final class RedBlackTree {
    static final boolean RED = true, BLACK = false;

    public static final class Node {
        public int key; public long value; public boolean color; public Node left, right, p;
        Node(int key, long value, boolean color, Node nil) { this.key = key; this.value = value; this.color = color; left = right = p = nil; }
    }

    public final Node nil;
    public Node root;
    public int size, rotations, recolors;
    public final int[] insertCases = new int[3], deleteCases = new int[4];

    public RedBlackTree() {
        nil = new Node(0, 0, BLACK, null);
        nil.left = nil.right = nil.p = nil;
        root = nil;
    }

    private void color(Node x, boolean c) { if (x.color != c) recolors++; x.color = c; }

    /** CLRS: LEFT-ROTATE(T, x). */
    void leftRotate(Node x) {
        Node y = x.right;
        x.right = y.left;
        if (y.left != nil) y.left.p = x;
        y.p = x.p;
        if (x.p == nil) root = y;
        else if (x == x.p.left) x.p.left = y;
        else x.p.right = y;
        y.left = x;
        x.p = y;
        rotations++;
    }

    /** CLRS: RIGHT-ROTATE(T, x). */
    void rightRotate(Node x) {
        Node y = x.left;
        x.left = y.right;
        if (y.right != nil) y.right.p = x;
        y.p = x.p;
        if (x.p == nil) root = y;
        else if (x == x.p.right) x.p.right = y;
        else x.p.left = y;
        y.right = x;
        x.p = y;
        rotations++;
    }

    public Node search(int k) {
        Node x = root;
        while (x != nil && k != x.key) x = k < x.key ? x.left : x.right;
        return x == nil ? null : x;
    }

    Node minimum(Node x) { while (x.left != nil) x = x.left; return x; }

    public Node maximum() {
        if (root == nil) return null;
        Node x = root;
        while (x.right != nil) x = x.right;
        return x;
    }

    /** CLRS: RB-INSERT(T, z). */
    public Node insert(int key, long value) {
        Node z = new Node(key, value, RED, nil), x = root, y = nil;
        while (x != nil) { y = x; x = z.key < x.key ? x.left : x.right; }
        z.p = y;
        if (y == nil) root = z;
        else if (z.key < y.key) y.left = z;
        else y.right = z;
        size++;
        insertFixup(z);
        return z;
    }

    /** CLRS: RB-INSERT-FIXUP(T, z). */
    void insertFixup(Node z) {
        while (z.p.color == RED) {
            if (z.p == z.p.p.left) {
                Node y = z.p.p.right;                    // uncle
                if (y.color == RED) {                    // case 1
                    insertCases[0]++;
                    color(z.p, BLACK); color(y, BLACK); color(z.p.p, RED);
                    z = z.p.p;
                } else {
                    if (z == z.p.right) { insertCases[1]++; z = z.p; leftRotate(z); }   // case 2
                    insertCases[2]++;                    // case 3
                    color(z.p, BLACK); color(z.p.p, RED);
                    rightRotate(z.p.p);
                }
            } else {                                     // mirror image
                Node y = z.p.p.left;
                if (y.color == RED) {
                    insertCases[0]++;
                    color(z.p, BLACK); color(y, BLACK); color(z.p.p, RED);
                    z = z.p.p;
                } else {
                    if (z == z.p.left) { insertCases[1]++; z = z.p; rightRotate(z); }
                    insertCases[2]++;
                    color(z.p, BLACK); color(z.p.p, RED);
                    leftRotate(z.p.p);
                }
            }
        }
        color(root, BLACK);
    }

    /** CLRS: RB-TRANSPLANT(T, u, v). */
    void transplant(Node u, Node v) {
        if (u.p == nil) root = v;
        else if (u == u.p.left) u.p.left = v;
        else u.p.right = v;
        v.p = u.p;
    }

    /** CLRS: RB-DELETE(T, z). */
    public void delete(Node z) {
        Node y = z, x;
        boolean yOriginalColor = y.color;
        if (z.left == nil) { x = z.right; transplant(z, z.right); }
        else if (z.right == nil) { x = z.left; transplant(z, z.left); }
        else {
            y = minimum(z.right);
            yOriginalColor = y.color;
            x = y.right;
            if (y != z.right) { transplant(y, y.right); y.right = z.right; y.right.p = y; }
            else x.p = y;
            transplant(z, y);
            y.left = z.left;
            y.left.p = y;
            y.color = z.color;
        }
        size--;
        if (yOriginalColor == BLACK) deleteFixup(x);
    }

    /** CLRS: RB-DELETE-FIXUP(T, x). */
    void deleteFixup(Node x) {
        while (x != root && x.color == BLACK) {
            if (x == x.p.left) {
                Node w = x.p.right;
                if (w.color == RED) { deleteCases[0]++; color(w, BLACK); color(x.p, RED); leftRotate(x.p); w = x.p.right; }
                if (w.left.color == BLACK && w.right.color == BLACK) { deleteCases[1]++; color(w, RED); x = x.p; }
                else {
                    if (w.right.color == BLACK) { deleteCases[2]++; color(w.left, BLACK); color(w, RED); rightRotate(w); w = x.p.right; }
                    deleteCases[3]++;
                    color(w, x.p.color); color(x.p, BLACK); color(w.right, BLACK);
                    leftRotate(x.p);
                    x = root;
                }
            } else {
                Node w = x.p.left;
                if (w.color == RED) { deleteCases[0]++; color(w, BLACK); color(x.p, RED); rightRotate(x.p); w = x.p.left; }
                if (w.right.color == BLACK && w.left.color == BLACK) { deleteCases[1]++; color(w, RED); x = x.p; }
                else {
                    if (w.left.color == BLACK) { deleteCases[2]++; color(w.right, BLACK); color(w, RED); leftRotate(w); w = x.p.left; }
                    deleteCases[3]++;
                    color(w, x.p.color); color(x.p, BLACK); color(w.left, BLACK);
                    rightRotate(x.p);
                    x = root;
                }
            }
        }
        color(x, BLACK);
    }

    public List<Node> inorder() {
        List<Node> out = new ArrayList<>();
        Deque<Node> st = new ArrayDeque<>();
        Node x = root;
        while (!st.isEmpty() || x != nil) {
            while (x != nil) { st.push(x); x = x.left; }
            x = st.pop(); out.add(x); x = x.right;
        }
        return out;
    }

    public int height() { return height(root); }
    int height(Node x) { return x == nil ? -1 : 1 + Math.max(height(x.left), height(x.right)); }

    public int blackHeight() {
        int bh = 0;
        for (Node x = root; x != nil; ) { x = x.left; if (x.color == BLACK) bh++; }
        return bh;
    }

    /** Checks the five red-black properties, BST order and parent links. Returns black-height or -1. */
    public int check() {
        if (nil.color != BLACK || root.color != BLACK || (root != nil && root.p != nil)) return -1;
        return check(root, Integer.MIN_VALUE, Integer.MAX_VALUE);
    }

    private int check(Node x, int lo, int hi) {
        if (x == nil) return 0;
        if (x.key < lo || x.key > hi) return -1;
        if ((x.left != nil && x.left.p != x) || (x.right != nil && x.right.p != x)) return -1;
        if (x.color == RED && (x.left.color == RED || x.right.color == RED)) return -1;
        int a = check(x.left, lo, x.key), b = check(x.right, x.key, hi);
        if (a < 0 || b < 0 || a != b) return -1;
        return a + (x.color == BLACK ? 1 : 0);
    }

    static String fmt(int sen) { return (sen / 100) + "." + String.format("%02d", sen % 100); }

    static List<String[]> load(Path csv) throws IOException {
        List<String[]> out = new ArrayList<>();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) if (!line.isBlank()) out.add(line.split(","));
        return out;
    }

    static RedBlackTree replay(List<String[]> events) {
        RedBlackTree t = new RedBlackTree();
        for (String[] e : events) {
            int price = Integer.parseInt(e[1]);
            if (e[0].equals("add")) t.insert(price, Long.parseLong(e[2]));
            else t.delete(t.search(price));
        }
        return t;
    }

    static List<String> report(RedBlackTree t) {
        StringBuilder sb = new StringBuilder();
        for (Node n : t.inorder()) sb.append(sb.length() > 0 ? " " : "").append(fmt(n.key));
        Node best = t.maximum();
        return List.of("Bid levels (low to high): " + sb,
                "Best bid: RM" + fmt(best.key) + " x " + best.value + " lots",
                "Levels: " + t.size + "  Height: " + t.height() + "  Black-height: " + t.blackHeight(),
                "Rotations: " + t.rotations + "  Recolourings: " + t.recolors,
                "Insert fixup cases 1/2/3: " + t.insertCases[0] + "/" + t.insertCases[1] + "/" + t.insertCases[2]
                        + "  Delete fixup cases 1/2/3/4: " + t.deleteCases[0] + "/" + t.deleteCases[1] + "/" + t.deleteCases[2] + "/" + t.deleteCases[3]);
    }

    public static void main(String[] args) throws IOException {
        RedBlackTree t = replay(load(Path.of(args.length > 0 ? args[0] : "../data/bid_book.csv")));
        System.out.println(String.join("\n", report(t)));
    }
}
