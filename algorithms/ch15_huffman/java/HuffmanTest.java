import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java HuffmanTest */
public final class HuffmanTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }
    private static final Map<List<Long>, Long> memo = new HashMap<>();

    /** Brute force: minimum over every sequence of pairwise merges of the sum of merged weights. */
    static long bestMergeCost(List<Long> ms) {
        if (ms.size() <= 1) return 0;
        List<Long> key = new ArrayList<>(ms); Collections.sort(key);
        Long hit = memo.get(key); if (hit != null) return hit;
        long best = Long.MAX_VALUE;
        for (int i = 0; i < key.size(); i++) for (int j = i + 1; j < key.size(); j++) {
            List<Long> rest = new ArrayList<>();
            for (int k = 0; k < key.size(); k++) if (k != i && k != j) rest.add(key.get(k));
            rest.add(key.get(i) + key.get(j));
            best = Math.min(best, key.get(i) + key.get(j) + bestMergeCost(rest));
        }
        memo.put(key, best);
        return best;
    }

    public static void main(String[] args) throws Exception {
        check(Huffman.build(List.of(), List.of()) == null, "empty");
        check(Huffman.codes(Huffman.build(List.of("x"), List.of(7L))).equals(Map.of("x", "0")), "single symbol");
        List<String> cs = List.of("a", "b", "c", "d", "e", "f");
        List<Long> cf = List.of(45L, 13L, 12L, 16L, 9L, 5L);
        Map<String, String> ct = Huffman.codes(Huffman.build(cs, cf));
        check(ct.equals(Map.of("a", "0", "b", "101", "c", "100", "d", "111", "e", "1101", "f", "1100")), "CLRS Figure 15.6 codes");
        check(Huffman.cost(cs, cf, ct) == 224, "CLRS cost 224");
        check(Huffman.codes(Huffman.build(List.of("a", "b", "c", "d"), List.of(1L, 1L, 1L, 1L)))
                .equals(Map.of("a", "00", "b", "01", "c", "10", "d", "11")), "deterministic ties");
        Random rng = new Random(153);
        for (int t = 0; t < 250; t++) {
            int n = 2 + rng.nextInt(5);
            List<String> s = new ArrayList<>(); List<Long> f = new ArrayList<>();
            for (int k = 0; k < n; k++) { s.add("" + (char) ('a' + k)); f.add(1L + rng.nextInt(20)); }
            Huffman.Node root = Huffman.build(s, f);
            Map<String, String> tb = Huffman.codes(root);
            check(Huffman.cost(s, f, tb) == bestMergeCost(f), "optimal vs brute force " + t);
            boolean pf = true;
            for (String a : tb.values()) for (String b : tb.values()) if (!a.equals(b) && b.startsWith(a)) pf = false;
            check(pf, "prefix-free " + t);
            List<String> text = new ArrayList<>();
            for (int k = 0; k < 30; k++) text.add(s.get(rng.nextInt(n)));
            check(Huffman.decode(Huffman.encode(text, tb), root).equals(text), "round trip " + t);
        }
        List<Huffman.Sym> rows = Huffman.load(Path.of("../data/gateway_status.csv"));
        List<String> syms = rows.stream().map(Huffman.Sym::symbol).toList();
        List<Long> freq = rows.stream().map(Huffman.Sym::count).toList();
        Map<String, String> tb = Huffman.codes(Huffman.build(syms, freq));
        check(tb.equals(Map.of("A", "1", "D", "010", "P", "000", "R", "0110", "T", "001", "F", "01111", "C", "01110")), "gateway codes");
        check(Huffman.cost(syms, freq, tb) == 218 && Huffman.fixedBits(freq) == 300, "gateway bits");
        System.out.println("All " + passed + " checks passed.");
    }
}
