import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.List;
import java.util.function.Consumer;

/**
 * Inorder tree walk (CLRS 4th ed., Section 12.1): print a branch's end-of-day account report
 * in account-number order from its BST index, in Θ(n) time. Preorder and postorder for comparison.
 *
 * Run: javac InorderTreeWalk.java && java InorderTreeWalk ../data/accounts.csv
 */
public final class InorderTreeWalk {
    public static final class Node {
        public final int key; public final long balance; public Node left, right, p;
        Node(int key, long balance) { this.key = key; this.balance = balance; }
    }

    private InorderTreeWalk() { }

    /** CLRS TREE-INSERT; returns the (possibly new) root. */
    static Node treeInsert(Node root, Node z) {
        Node y = null, x = root;
        while (x != null) { y = x; x = z.key < x.key ? x.left : x.right; }
        z.p = y;
        if (y == null) return z;
        if (z.key < y.key) y.left = z; else y.right = z;
        return root;
    }

    static Node build(List<long[]> rows) {
        Node root = null;
        for (long[] r : rows) root = treeInsert(root, new Node((int) r[0], r[1]));
        return root;
    }

    /** CLRS: INORDER-TREE-WALK(x). */
    public static void inorderTreeWalk(Node x, Consumer<Node> visit) {
        if (x != null) {
            inorderTreeWalk(x.left, visit);
            visit.accept(x);                         // CLRS: print x.key
            inorderTreeWalk(x.right, visit);
        }
    }

    /** Same order with an explicit stack (no recursion). */
    public static List<Node> inorderIterative(Node root) {
        List<Node> out = new ArrayList<>();
        Deque<Node> stack = new ArrayDeque<>();
        Node x = root;
        while (!stack.isEmpty() || x != null) {
            while (x != null) { stack.push(x); x = x.left; }
            x = stack.pop();
            out.add(x);
            x = x.right;
        }
        return out;
    }

    /** CLRS: PREORDER-TREE-WALK(x). */
    public static void preorder(Node x, List<Node> out) {
        if (x != null) { out.add(x); preorder(x.left, out); preorder(x.right, out); }
    }

    /** CLRS: POSTORDER-TREE-WALK(x). */
    public static void postorder(Node x, List<Node> out) {
        if (x != null) { postorder(x.left, out); postorder(x.right, out); out.add(x); }
    }

    static long subtreeTotal(Node x) { return x == null ? 0 : subtreeTotal(x.left) + subtreeTotal(x.right) + x.balance; }

    static int height(Node x) { return x == null ? -1 : 1 + Math.max(height(x.left), height(x.right)); }

    static List<long[]> load(Path csv) throws IOException {
        List<long[]> out = new ArrayList<>();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",");
            out.add(new long[] { Long.parseLong(f[0]), Long.parseLong(f[2]) });
        }
        return out;
    }

    static String keys(List<Node> xs) {
        StringBuilder sb = new StringBuilder();
        for (Node n : xs) sb.append(sb.length() > 0 ? " " : "").append(n.key);
        return sb.toString();
    }

    static List<String> report(List<long[]> rows) {
        Node root = build(rows);
        List<Node> lines = new ArrayList<>();
        inorderTreeWalk(root, lines::add);
        long total = 0;
        StringBuilder sb = new StringBuilder();
        for (Node n : lines) { total += n.balance; sb.append(sb.length() > 0 ? ", " : "").append(n.key).append(" RM").append(n.balance); }
        List<Node> pre = new ArrayList<>(), post = new ArrayList<>();
        preorder(root, pre);
        postorder(root, post);
        return List.of("Report: " + sb,
                "Accounts: " + lines.size() + "  Total: RM" + total + "  Height: " + height(root),
                "Preorder (backup): " + keys(pre),
                "Postorder: " + keys(post),
                "Left subtree total: RM" + subtreeTotal(root.left) + "  Right subtree total: RM" + subtreeTotal(root.right));
    }

    public static void main(String[] args) throws IOException {
        System.out.println(String.join("\n", report(load(Path.of(args.length > 0 ? args[0] : "../data/accounts.csv")))));
    }
}
