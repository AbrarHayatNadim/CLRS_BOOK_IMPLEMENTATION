import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

/**
 * Kruskal's minimum-spanning-tree algorithm (CLRS 4th ed., Section 21.2) with a disjoint-set
 * forest (union by rank + path compression, CLRS 19.3): connect 8 district towns around Dhaka
 * with fibre-optic cable at the least total trench length.
 *
 * Tie-break (same as the Python version): equal weights keep file order (List.sort is stable).
 *
 * Run: javac Kruskal.java && java Kruskal ../data/fibre_routes.csv
 */
public final class Kruskal {
    public record Edge(int u, int v, int w) { }

    /** Disjoint-set forest: MAKE-SET, FIND-SET, UNION. */
    public static final class DisjointSet {
        private final int[] p, rank;

        public DisjointSet(int n) {
            p = new int[n];
            rank = new int[n];
            for (int i = 0; i < n; i++) p[i] = i;           // MAKE-SET(i)
        }

        public int findSet(int x) {                         // FIND-SET with path compression
            if (p[x] != x) p[x] = findSet(p[x]);
            return p[x];
        }

        public void union(int x, int y) {                   // UNION = LINK(FIND-SET(x), FIND-SET(y))
            x = findSet(x);
            y = findSet(y);
            if (rank[x] > rank[y]) p[y] = x;
            else {
                p[x] = y;
                if (rank[x] == rank[y]) rank[y]++;
            }
        }
    }

    public static final class Network {
        public final List<String> names = new ArrayList<>();
        public final List<Edge> edges = new ArrayList<>();

        int idx(String s) {
            int i = names.indexOf(s);
            if (i >= 0) return i;
            names.add(s);
            return names.size() - 1;
        }
    }

    private Kruskal() { }

    /** CLRS MST-KRUSKAL(G, w). Returns a minimum spanning forest. */
    public static List<Edge> mst(int n, List<Edge> edges) {
        List<Edge> a = new ArrayList<>();
        DisjointSet ds = new DisjointSet(n);
        List<Edge> order = new ArrayList<>(edges);
        order.sort(Comparator.comparingInt(Edge::w));      // stable: ties keep file order
        for (Edge e : order) {
            if (ds.findSet(e.u()) != ds.findSet(e.v())) {   // different trees: safe edge
                a.add(e);
                ds.union(e.u(), e.v());
            }
        }
        return a;
    }

    static Network load(Path csv) throws IOException {
        Network net = new Network();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",");
            int u = net.idx(f[0]), v = net.idx(f[1]);
            net.edges.add(new Edge(u, v, Integer.parseInt(f[2].trim())));
        }
        return net;
    }

    public static void main(String[] args) throws IOException {
        Network net = load(Path.of(args.length > 0 ? args[0] : "../data/fibre_routes.csv"));
        List<Edge> a = mst(net.names.size(), net.edges);
        List<String> parts = new ArrayList<>();
        int total = 0, all = 0;
        for (Edge e : a) { parts.add(net.names.get(e.u()) + "-" + net.names.get(e.v()) + " " + e.w()); total += e.w(); }
        for (Edge e : net.edges) all += e.w();
        System.out.println("Fibre links: " + String.join(", ", parts));
        System.out.println("Total: " + total + " km of " + all + " km candidate routes, " + a.size() + " links");
    }
}
