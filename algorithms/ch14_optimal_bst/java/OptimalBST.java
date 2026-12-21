import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

/**
 * Optimal binary search tree (CLRS 4th ed., Section 14.5): a spell-checker's lookup tree for
 * banking chat, where frequent words are found fastest. Integer weights (searches per 100
 * lookups) keep the arithmetic exact. p[k] (0-based) weighs key k_{k+1}; q[k] weighs dummy d_k.
 * Tables use CLRS indices: e[i][j] for 1 <= i <= n + 1, i - 1 <= j <= n.
 *
 * Run: javac OptimalBST.java && java OptimalBST ../data/spellcheck_lookups.csv
 */
public final class OptimalBST {
    public static final class Counter { public long checks; }

    public record Tables(long[][] e, long[][] w, int[][] root) { }

    /** A key node (r >= 1) with children, or a dummy leaf d_dummy (r == 0). */
    public record Node(int r, int dummy, Node left, Node right) {
        boolean isDummy() { return r == 0; }
    }

    public record Lookups(List<String> words, int[] p, int[] q) { }

    private OptimalBST() { }

    /** CLRS OPTIMAL-BST(p, q, n). */
    public static Tables optimalBst(int[] p, int[] q, Counter c) {
        int n = p.length;
        if (q.length != n + 1) throw new IllegalArgumentException("need n + 1 miss weights");
        long[][] e = new long[n + 2][n + 1], w = new long[n + 2][n + 1];
        int[][] root = new int[n + 2][n + 1];
        for (int i = 1; i <= n + 1; i++) { e[i][i - 1] = q[i - 1]; w[i][i - 1] = q[i - 1]; }
        for (int l = 1; l <= n; l++) {               // CLRS: for l = 1 to n
            for (int i = 1; i <= n - l + 1; i++) {
                int j = i + l - 1;
                e[i][j] = Long.MAX_VALUE;            // infinity
                w[i][j] = w[i][j - 1] + p[j - 1] + q[j];
                for (int r = i; r <= j; r++) {       // CLRS: for r = i to j
                    long t = e[i][r - 1] + e[r + 1][j] + w[i][j];
                    if (c != null) c.checks++;
                    if (t < e[i][j]) { e[i][j] = t; root[i][j] = r; }
                }
            }
        }
        return new Tables(e, w, root);
    }

    /** CLRS Exercise 14.5-1 CONSTRUCT-OPTIMAL-BST. */
    public static Node construct(int[][] root, int i, int j) {
        if (j < i) return new Node(0, j, null, null);
        int r = root[i][j];
        return new Node(r, -1, construct(root, i, r - 1), construct(root, r + 1, j));
    }

    /** Sum of (depth + 1) * weight over keys and dummies. */
    public static long treeCost(Node t, int[] p, int[] q, int depth) {
        if (t.isDummy()) return (long) (depth + 1) * q[t.dummy()];
        return (long) (depth + 1) * p[t.r() - 1] + treeCost(t.left(), p, q, depth + 1) + treeCost(t.right(), p, q, depth + 1);
    }

    public static Node middleTree(int i, int j) {
        if (j < i) return new Node(0, j, null, null);
        int r = (i + j) / 2;
        return new Node(r, -1, middleTree(i, r - 1), middleTree(r + 1, j));
    }

    public static String show(Node t, List<String> words) {
        if (t.isDummy()) return "";
        String l = show(t.left(), words), r = show(t.right(), words);
        if (l.isEmpty() && r.isEmpty()) return words.get(t.r() - 1);
        return words.get(t.r() - 1) + "(" + (l.isEmpty() ? "-" : l) + ", " + (r.isEmpty() ? "-" : r) + ")";
    }

    public static String perLookup(long cost, long total) {
        long hundredths = (cost * 100 + total / 2) / total;
        return hundredths / 100 + "." + String.format("%02d", hundredths % 100);
    }

    static Lookups load(Path csv) throws IOException {
        List<String> words = new ArrayList<>();
        List<Integer> p = new ArrayList<>(), q = new ArrayList<>();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",", -1);
            if (f[0].equals("key")) { words.add(f[1]); p.add(Integer.parseInt(f[2].trim())); }
            else q.add(Integer.parseInt(f[2].trim()));
        }
        return new Lookups(words, p.stream().mapToInt(Integer::intValue).toArray(), q.stream().mapToInt(Integer::intValue).toArray());
    }

    public static void main(String[] args) throws IOException {
        Lookups d = load(Path.of(args.length > 0 ? args[0] : "../data/spellcheck_lookups.csv"));
        int n = d.words().size();
        long total = 0;
        for (int x : d.p()) total += x;
        for (int x : d.q()) total += x;
        Counter c = new Counter();
        Tables t = optimalBst(d.p(), d.q(), c);
        Node tree = construct(t.root(), 1, n);
        long mid = treeCost(middleTree(1, n), d.p(), d.q(), 0);
        System.out.println("Words: " + String.join(" ", d.words()));
        System.out.println("Expected cost: " + perLookup(t.e()[1][n], total) + " comparisons per lookup (e[1," + n + "] = "
                + t.e()[1][n] + " per " + total + ")");
        System.out.println("Root: " + d.words().get(t.root()[1][n] - 1));
        System.out.println("Tree: " + show(tree, d.words()));
        System.out.println("Middle-root tree: " + perLookup(mid, total) + " comparisons per lookup");
        System.out.println("Subproblems: " + n * (n + 1) / 2 + "  Root checks: " + c.checks);
    }
}
