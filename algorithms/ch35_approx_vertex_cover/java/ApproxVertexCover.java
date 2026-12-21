import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.TreeSet;

/**
 * APPROX-VERTEX-COVER (CLRS 4th ed., Section 35.1): place security cameras at mall corridor
 * junctions so every corridor is watched. Repeatedly take the first remaining corridor (u, v),
 * put cameras at both ends and drop every corridor they watch. The picked corridors form a
 * matching, so the cover is at most twice the optimum (Theorem 35.1). The exact optimum is
 * found by brute force over all subsets to report the real ratio.
 *
 * Run: javac ApproxVertexCover.java && java ApproxVertexCover ../data/mall_corridors.csv
 */
public final class ApproxVertexCover {
    public record Result(TreeSet<Integer> cover, List<int[]> picked) { }

    public record Graph(List<String> names, List<int[]> edges) { }

    private ApproxVertexCover() { }

    /** CLRS APPROX-VERTEX-COVER; the "arbitrary" edge is the first remaining one. */
    public static Result approxVertexCover(int n, List<int[]> edges) {
        TreeSet<Integer> c = new TreeSet<>();                 // C = {}
        List<int[]> remaining = new ArrayList<>(edges);       // E' = G.E
        List<int[]> picked = new ArrayList<>();
        while (!remaining.isEmpty()) {                        // while E' != {}
            int u = remaining.get(0)[0], v = remaining.get(0)[1];
            picked.add(new int[] { u, v });
            c.add(u);                                         // C = C U {u, v}
            c.add(v);
            remaining.removeIf(e -> e[0] == u || e[1] == u || e[0] == v || e[1] == v);
        }
        return new Result(c, picked);
    }

    public static boolean isCover(List<int[]> edges, java.util.Set<Integer> c) {
        for (int[] e : edges) if (!c.contains(e[0]) && !c.contains(e[1])) return false;
        return true;
    }

    /** Exact minimum vertex cover: the lowest bitmask among the smallest covers (same as Python). */
    public static TreeSet<Integer> optimalVertexCover(int n, List<int[]> edges) {
        int best = (1 << n) - 1;
        for (int mask = 0; mask < (1 << n); mask++) {
            if (Integer.bitCount(mask) >= Integer.bitCount(best)) continue;
            boolean ok = true;
            for (int[] e : edges) if ((mask >> e[0] & 1) == 0 && (mask >> e[1] & 1) == 0) { ok = false; break; }
            if (ok) best = mask;
        }
        TreeSet<Integer> out = new TreeSet<>();
        for (int i = 0; i < n; i++) if ((best >> i & 1) == 1) out.add(i);
        return out;
    }

    static Graph load(Path csv) throws IOException {
        List<String> names = new ArrayList<>();
        List<int[]> edges = new ArrayList<>();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",");
            for (int k = 0; k < 2; k++) if (!names.contains(f[k])) names.add(f[k]);
            edges.add(new int[] { names.indexOf(f[0]), names.indexOf(f[1]) });
        }
        return new Graph(names, edges);
    }

    static String sortedNames(List<String> names, TreeSet<Integer> set) {
        List<String> out = new ArrayList<>();
        for (int i : set) out.add(names.get(i));
        out.sort(null);
        return String.join(" ", out);
    }

    public static void main(String[] args) throws IOException {
        Graph g = load(Path.of(args.length > 0 ? args[0] : "../data/mall_corridors.csv"));
        int n = g.names().size();
        Result r = approxVertexCover(n, g.edges());
        TreeSet<Integer> opt = optimalVertexCover(n, g.edges());
        List<String> p = new ArrayList<>();
        for (int[] e : r.picked()) p.add(g.names().get(e[0]) + "-" + g.names().get(e[1]));
        System.out.println("Picked corridors: " + String.join(", ", p));
        System.out.println("Cameras (approx): " + sortedNames(g.names(), r.cover()) + " = " + r.cover().size());
        System.out.println("Cameras (optimum): " + sortedNames(g.names(), opt) + " = " + opt.size());
        System.out.printf("Ratio: %d/%d = %.2f (guarantee <= 2)%n", r.cover().size(), opt.size(),
                (double) r.cover().size() / opt.size());
    }
}
