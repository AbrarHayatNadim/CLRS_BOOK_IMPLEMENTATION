import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/**
 * Transitive closure (CLRS 4th ed., Section 23.2): in a finance department's approval hierarchy,
 * who can approve whom, directly or through a chain of delegation?
 *
 * t_ij = t_ij OR (t_ik AND t_kj) for k = 0..n-1: Floyd-Warshall with Boolean operations.
 * Same iteration order and output as the Python version.
 *
 * Run: javac TransitiveClosure.java && java TransitiveClosure ../data/approval_rights.csv
 */
public final class TransitiveClosure {
    public record Graph(List<String> names, List<int[]> edges) { }

    public static final class Result {
        public final int[][] t; public final int[] added;
        Result(int[][] t, int[] added) { this.t = t; this.added = added; }
    }

    private TransitiveClosure() { }

    /** CLRS TRANSITIVE-CLOSURE(G, n), in place. */
    public static Result closure(int n, List<int[]> edges) {
        int[][] t = new int[n][n];
        for (int i = 0; i < n; i++) t[i][i] = 1;                    // t_ii = 1
        for (int[] e : edges) t[e[0]][e[1]] = 1;                   // t_ij = 1 for each edge
        int[] added = new int[n];
        for (int k = 0; k < n; k++)                                 // CLRS: for k = 1 to n
            for (int i = 0; i < n; i++) {
                if (t[i][k] == 0) continue;
                for (int j = 0; j < n; j++)
                    if (t[k][j] == 1 && t[i][j] == 0) { t[i][j] = 1; added[k]++; }  // t_ij OR (t_ik AND t_kj)
            }
        return new Result(t, added);
    }

    public static List<int[]> mutualPairs(int[][] t) {
        List<int[]> out = new ArrayList<>();
        for (int i = 0; i < t.length; i++)
            for (int j = i + 1; j < t.length; j++) if (t[i][j] == 1 && t[j][i] == 1) out.add(new int[] {i, j});
        return out;
    }

    static Graph load(Path csv) throws IOException {
        List<String> names = new ArrayList<>();
        List<String[]> raw = new ArrayList<>();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.trim().split(",");
            for (int k = 0; k < 2; k++) if (!names.contains(f[k])) names.add(f[k]);
            raw.add(f);
        }
        List<int[]> edges = new ArrayList<>();
        for (String[] f : raw) edges.add(new int[] {names.indexOf(f[0]), names.indexOf(f[1])});
        return new Graph(names, edges);
    }

    static List<String> report(Graph g) {
        List<String> nm = g.names();
        int n = nm.size();
        Result r = closure(n, g.edges());
        List<String> out = new ArrayList<>();
        out.add("Can approve (row approves column, 1 = yes):");
        StringBuilder h = new StringBuilder("     ");
        for (String v : nm) h.append(String.format("%5s", v));
        out.add(h.toString());
        for (int i = 0; i < n; i++) {
            StringBuilder sb = new StringBuilder(String.format("%-5s", nm.get(i)));
            for (int x : r.t[i]) sb.append(String.format("%5d", x));
            out.add(sb.toString());
        }
        Set<Long> direct = new HashSet<>();
        for (int[] e : g.edges()) if (e[0] != e[1]) direct.add((long) e[0] * n + e[1]);
        int total = 0;
        for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) if (i != j) total += r.t[i][j];
        out.add("Direct rights: " + direct.size() + "  Total rights after closure: " + total + "  New indirect rights: " + (total - direct.size()));
        List<String> parts = new ArrayList<>();
        for (int k = 0; k < n; k++) parts.add(nm.get(k) + "=" + r.added[k]);
        out.add("New 1s per round k: " + String.join(", ", parts));
        for (int i = 0; i < n; i++) {
            List<String> who = new ArrayList<>();
            for (int j = 0; j < n; j++) if (j != i && r.t[i][j] == 1) who.add(nm.get(j));
            out.add(nm.get(i) + " can approve: " + (who.isEmpty() ? "(nobody)" : String.join(" ", who)));
        }
        List<String> flags = new ArrayList<>();
        for (int[] p : mutualPairs(r.t)) flags.add(nm.get(p[0]) + "-" + nm.get(p[1]));
        out.add("Mutual approvers (SoD risk): " + (flags.isEmpty() ? "none" : String.join(", ", flags)));
        return out;
    }

    public static void main(String[] args) throws IOException {
        Graph g = load(Path.of(args.length > 0 ? args[0] : "../data/approval_rights.csv"));
        for (String line : report(g)) System.out.println(line);
    }
}
