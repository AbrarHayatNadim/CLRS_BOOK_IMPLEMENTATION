import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * Rooted trees with unbounded branching, left-child right-sibling representation
 * (CLRS 4th ed., Section 10.3): a company org chart. Each node keeps p, leftChild and
 * rightSibling, whatever its number of direct reports.
 *
 * Run: javac OrgChart.java && java OrgChart ../data/org_chart.csv
 */
public final class OrgChart {
    public static final class TreeNode {
        public final String key, title;
        public TreeNode p, leftChild, rightSibling;
        public TreeNode(String key, String title) { this.key = key; this.title = title; }
    }

    public static final class LCRSTree {
        public TreeNode root;
        public final Map<String, TreeNode> nodes = new HashMap<>();

        public void makeRoot(TreeNode x) {
            if (root != null) throw new IllegalArgumentException("tree already has a root");
            root = x; nodes.put(x.key, x);
        }
        /** Make x the new leftmost child of parent: O(1). */
        public void addChild(TreeNode parent, TreeNode x) {
            if (x.p != null || x == root) throw new IllegalArgumentException(x.key + " already has a place in the tree");
            if (isAncestor(x, parent)) throw new IllegalArgumentException("cannot place a node under its own descendant");
            x.p = parent;
            x.rightSibling = parent.leftChild;
            parent.leftChild = x;
            nodes.put(x.key, x);
        }
        boolean isAncestor(TreeNode a, TreeNode b) {
            for (; b != null; b = b.p) if (b == a) return true;
            return false;
        }
        public List<TreeNode> children(TreeNode x) {
            List<TreeNode> out = new ArrayList<>();
            for (TreeNode y = x.leftChild; y != null; y = y.rightSibling) out.add(y);
            return out;
        }
        /** Proper descendants of x in preorder, using an explicit stack. */
        public List<TreeNode> descendants(TreeNode x) {
            List<TreeNode> out = new ArrayList<>();
            ArrayDeque<TreeNode> stack = new ArrayDeque<>();
            if (x.leftChild != null) stack.push(x.leftChild);
            while (!stack.isEmpty()) {
                TreeNode y = stack.pop();
                out.add(y);
                if (y.rightSibling != null) stack.push(y.rightSibling);
                if (y.leftChild != null) stack.push(y.leftChild);
            }
            return out;
        }
        public List<String> preorder() {
            List<String> out = new ArrayList<>();
            if (root == null) return out;
            out.add(root.key);
            for (TreeNode y : descendants(root)) out.add(y.key);
            return out;
        }
        public int headcount(String key) { return descendants(nodes.get(key)).size(); }
        public List<String> chainToRoot(String key) {
            List<String> out = new ArrayList<>();
            for (TreeNode x = nodes.get(key); x != null; x = x.p) out.add(x.key);
            return out;
        }
        public int depth() {
            int best = 0;
            ArrayDeque<Object[]> stack = new ArrayDeque<>();
            if (root != null) stack.push(new Object[] { root, 1 });
            while (!stack.isEmpty()) {
                Object[] e = stack.pop();
                TreeNode x = (TreeNode) e[0]; int d = (Integer) e[1];
                best = Math.max(best, d);
                if (x.rightSibling != null) stack.push(new Object[] { x.rightSibling, d });
                if (x.leftChild != null) stack.push(new Object[] { x.leftChild, d + 1 });
            }
            return best;
        }
        /** Remove the subtree rooted at x from its parent's child chain. */
        public void detach(TreeNode x) {
            TreeNode par = x.p;
            if (par == null) throw new IllegalArgumentException("cannot detach the root");
            if (par.leftChild == x) par.leftChild = x.rightSibling;
            else {
                TreeNode y = par.leftChild;
                while (y.rightSibling != x) y = y.rightSibling;
                y.rightSibling = x.rightSibling;
            }
            x.p = null; x.rightSibling = null;
        }
        public void move(String key, String newManager) {
            TreeNode x = nodes.get(key), m = nodes.get(newManager);
            if (isAncestor(x, m)) throw new IllegalArgumentException("cannot move a manager under their own report");
            detach(x);
            addChild(m, x);
        }
    }

    private OrgChart() { }

    /** Build the tree; rows are added in reverse so prepending keeps the file's order. */
    static LCRSTree load(Path csv) throws IOException {
        List<String> lines = Files.readAllLines(csv);
        List<String[]> rows = new ArrayList<>();
        for (String line : lines.subList(1, lines.size())) if (!line.isBlank()) rows.add(line.split(",", -1));
        LCRSTree t = new LCRSTree();
        Map<String, TreeNode> made = new HashMap<>();
        for (String[] r : rows) made.put(r[0], new TreeNode(r[0], r[1]));
        for (String[] r : rows) if (r[2].isEmpty()) t.makeRoot(made.get(r[0]));
        for (int k = rows.size() - 1; k >= 0; k--) {
            String[] r = rows.get(k);
            if (!r[2].isEmpty()) t.addChild(made.get(r[2]), made.get(r[0]));
        }
        return t;
    }

    static String heads(LCRSTree t, List<TreeNode> hs) {
        List<String> parts = new ArrayList<>();
        for (TreeNode h : hs) parts.add(h.key + " " + t.headcount(h.key));
        return String.join(", ", parts);
    }

    public static void main(String[] args) throws IOException {
        LCRSTree t = load(Path.of(args.length > 0 ? args[0] : "../data/org_chart.csv"));
        System.out.println("Preorder: " + String.join(", ", t.preorder()));
        List<TreeNode> hs = t.children(t.root);
        System.out.println("Headcount: " + heads(t, hs));
        System.out.println("Chain FE: " + String.join(" > ", t.chainToRoot("FE")) + "  Levels: " + t.depth());
        t.move("TRS", "COO");
        System.out.println("After moving TRS under COO: " + heads(t, hs));
    }
}
