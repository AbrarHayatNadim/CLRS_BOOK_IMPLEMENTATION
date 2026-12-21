import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashSet;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;

/**
 * GREEDY-SET-COVER (CLRS 4th ed., Section 35.3): an electronics assembler needs 12 component types
 * and wants as few distributors as possible. Repeatedly choose the distributor that stocks the most
 * parts not yet covered (ties: first in the file). |C| <= H(max |S|) * |C*| (Theorem 35.4).
 * The exact optimum is found by brute force over all subfamilies.
 *
 * Run: javac GreedySetCover.java && java GreedySetCover ../data/suppliers.csv
 */
public final class GreedySetCover {
    public record Instance(List<String> names, List<Set<String>> family, List<String> parts) { }

    private GreedySetCover() { }

    /** CLRS GREEDY-SET-COVER; returns indices of chosen sets in order. */
    public static <E> List<Integer> greedySetCover(Set<E> x, List<Set<E>> f) {
        Set<E> u = new HashSet<>(x);                          // U = X
        List<Integer> c = new ArrayList<>();                  // C = {}
        while (!u.isEmpty()) {                                // while U != {}
            int best = -1, bestGain = 0;
            for (int i = 0; i < f.size(); i++) {              // S maximising |S ∩ U|; ties to the first
                int g = 0;
                for (E e : f.get(i)) if (u.contains(e)) g++;
                if (g > bestGain) { best = i; bestGain = g; }
            }
            if (best < 0) throw new IllegalArgumentException("the family does not cover X");
            u.removeAll(f.get(best));                         // U = U - S
            c.add(best);                                      // C = C U {S}
        }
        return c;
    }

    public static <E> boolean covers(Set<E> x, List<Set<E>> f, List<Integer> chosen) {
        Set<E> got = new HashSet<>();
        for (int i : chosen) got.addAll(f.get(i));
        return got.containsAll(x);
    }

    /** Exact minimum: lowest bitmask among the smallest covering subfamilies (same as Python). */
    public static <E> List<Integer> optimalSetCover(Set<E> x, List<Set<E>> f) {
        int m = f.size(), best = -1;
        for (int mask = 0; mask < (1 << m); mask++) {
            if (best >= 0 && Integer.bitCount(mask) >= Integer.bitCount(best)) continue;
            if (covers(x, f, bits(mask, m))) best = mask;
        }
        if (best < 0) throw new IllegalArgumentException("the family does not cover X");
        return bits(best, m);
    }

    static List<Integer> bits(int mask, int m) {
        List<Integer> out = new ArrayList<>();
        for (int i = 0; i < m; i++) if ((mask >> i & 1) == 1) out.add(i);
        return out;
    }

    public static double harmonic(int d) {
        double h = 0;
        for (int k = 1; k <= d; k++) h += 1.0 / k;
        return h;
    }

    static Instance load(Path csv) throws IOException {
        List<String> lines = Files.readAllLines(csv);
        List<String> names = new ArrayList<>();
        List<Set<String>> fam = new ArrayList<>();
        LinkedHashSet<String> parts = new LinkedHashSet<>();
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",");
            names.add(f[0]);
            List<String> items = Arrays.asList(f[1].split(";"));
            fam.add(new HashSet<>(items));
            parts.addAll(items);
        }
        return new Instance(names, fam, new ArrayList<>(parts));
    }

    static String join(List<String> names, List<Integer> idx) {
        List<String> out = new ArrayList<>();
        for (int i : idx) out.add(names.get(i));
        return String.join(", ", out);
    }

    public static void main(String[] args) throws IOException {
        Instance in = load(Path.of(args.length > 0 ? args[0] : "../data/suppliers.csv"));
        Set<String> x = new HashSet<>(in.parts());
        List<Integer> c = greedySetCover(x, in.family());
        List<Integer> opt = optimalSetCover(x, in.family());
        int d = 0;
        for (Set<String> s : in.family()) d = Math.max(d, s.size());
        System.out.println("Parts needed: " + x.size() + "  Suppliers offered: " + in.family().size());
        System.out.println("Greedy picks: " + join(in.names(), c) + " = " + c.size());
        System.out.println("Optimum: " + join(in.names(), opt) + " = " + opt.size());
        System.out.printf("Ratio: %d/%d = %.2f (guarantee <= H(%d) = %.2f)%n", c.size(), opt.size(),
                (double) c.size() / opt.size(), d, harmonic(d));
    }
}
