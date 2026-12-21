import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.Deque;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.PriorityQueue;

/**
 * Huffman codes (CLRS 4th ed., Section 15.3): compress the status column of a
 * payment gateway's message log. Ties are broken deterministically, exactly as in
 * the Python version: queue key (frequency, sequence number); leaves numbered
 * 0..n-1 in input order, internal nodes n, n+1, ... as created; the first tree
 * extracted becomes the left child (bit 0). A one-symbol alphabet gets code "0".
 *
 * Run: javac Huffman.java && java Huffman ../data/gateway_status.csv
 */
public final class Huffman {
    public static final class Node {
        final long freq; final int seq; final String symbol; final Node left, right;
        Node(long freq, int seq, String symbol, Node left, Node right) {
            this.freq = freq; this.seq = seq; this.symbol = symbol; this.left = left; this.right = right;
        }
        boolean leaf() { return symbol != null; }
    }

    public record Sym(String symbol, String status, long count) { }

    private Huffman() { }

    /** CLRS: HUFFMAN(C). symbols[k] has frequency freq[k]. Returns the root, or null if empty. */
    public static Node build(List<String> symbols, List<Long> freq) {
        int n = symbols.size();
        if (n == 0) return null;
        PriorityQueue<Node> q = new PriorityQueue<>(
                Comparator.comparingLong((Node v) -> v.freq).thenComparingInt(v -> v.seq));
        for (int k = 0; k < n; k++) q.add(new Node(freq.get(k), k, symbols.get(k), null, null));
        int seq = n;
        for (int i = 0; i < n - 1; i++) {            // CLRS: for i = 1 to n - 1
            Node x = q.poll();                       // x = EXTRACT-MIN(Q)
            Node y = q.poll();                       // y = EXTRACT-MIN(Q)
            q.add(new Node(x.freq + y.freq, seq++, null, x, y));   // z.left = x, z.right = y; INSERT(Q, z)
        }
        return q.poll();
    }

    /** Code word per symbol: 0 = left, 1 = right. */
    public static Map<String, String> codes(Node root) {
        Map<String, String> out = new LinkedHashMap<>();
        if (root == null) return out;
        if (root.leaf()) { out.put(root.symbol, "0"); return out; }
        Deque<Object[]> stack = new ArrayDeque<>();
        stack.push(new Object[] {root, ""});
        while (!stack.isEmpty()) {
            Object[] e = stack.pop();
            Node v = (Node) e[0]; String path = (String) e[1];
            if (v.leaf()) { out.put(v.symbol, path); continue; }
            stack.push(new Object[] {v.right, path + "1"});
            stack.push(new Object[] {v.left, path + "0"});
        }
        return out;
    }

    public static String encode(List<String> text, Map<String, String> table) {
        StringBuilder sb = new StringBuilder();
        for (String c : text) sb.append(table.get(c));
        return sb.toString();
    }

    public static List<String> decode(String bits, Node root) {
        List<String> out = new ArrayList<>();
        if (root.leaf()) { for (int i = 0; i < bits.length(); i++) out.add(root.symbol); return out; }
        Node v = root;
        for (char b : bits.toCharArray()) {
            v = b == '0' ? v.left : v.right;
            if (v.leaf()) { out.add(v.symbol); v = root; }
        }
        return out;
    }

    /** B(T) = sum of freq * code length. */
    public static long cost(List<String> symbols, List<Long> freq, Map<String, String> table) {
        long b = 0;
        for (int k = 0; k < symbols.size(); k++) b += freq.get(k) * table.get(symbols.get(k)).length();
        return b;
    }

    public static long fixedBits(List<Long> freq) {
        if (freq.isEmpty()) return 0;
        int bits = Math.max(1, 32 - Integer.numberOfLeadingZeros(freq.size() - 1));   // ceil(lg n)
        long total = 0;
        for (long f : freq) total += f;
        return bits * total;
    }

    static List<Sym> load(Path csv) throws IOException {
        List<Sym> out = new ArrayList<>();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] p = line.split(",");
            out.add(new Sym(p[0], p[1], Long.parseLong(p[2])));
        }
        return out;
    }

    public static void main(String[] args) throws IOException {
        List<Sym> rows = load(Path.of(args.length > 0 ? args[0] : "../data/gateway_status.csv"));
        List<String> syms = rows.stream().map(Sym::symbol).toList();
        List<Long> freq = rows.stream().map(Sym::count).toList();
        Map<String, String> table = codes(build(syms, freq));
        List<String> parts = new ArrayList<>();
        for (String s : syms) parts.add(s + "=" + table.get(s));
        System.out.println("Codes: " + String.join(", ", parts));
        long b = cost(syms, freq, table), fx = fixedBits(freq);
        System.out.println(String.format(Locale.ROOT, "Encoded bits: %d  Fixed-length bits: %d  Saved: %.1f%%", b, fx, 100.0 * (fx - b) / fx));
    }
}
