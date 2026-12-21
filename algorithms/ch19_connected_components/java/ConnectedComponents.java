import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Connected components with disjoint sets (CLRS 4th ed., Section 19.1): accounts that logged in
 * from the same device are linked; each component is a candidate fraud ring.
 * CONNECTED-COMPONENTS(G) and SAME-COMPONENT(u, v) over a disjoint-set forest (Section 19.3).
 *
 * Run: javac ConnectedComponents.java && java ConnectedComponents ../data/device_logins.csv
 */
public final class ConnectedComponents<T> {
    private final Map<T, T> p = new HashMap<>();
    private final Map<T, Integer> rank = new HashMap<>();
    private final List<T> vertices;
    int unions = 0;

    void makeSet(T x) { p.put(x, x); rank.put(x, 0); }                 // CLRS: MAKE-SET

    T findSet(T x) {                                                     // CLRS: FIND-SET, path compression
        T root = x;
        while (!p.get(root).equals(root)) root = p.get(root);
        while (!p.get(x).equals(root)) { T next = p.get(x); p.put(x, root); x = next; }
        return root;
    }

    void union(T x, T y) {                                               // CLRS: UNION / LINK by rank
        x = findSet(x); y = findSet(y);
        if (x.equals(y)) return;
        if (rank.get(x) > rank.get(y)) p.put(y, x);
        else { p.put(x, y); if (rank.get(x).equals(rank.get(y))) rank.put(y, rank.get(y) + 1); }
    }

    /** CLRS CONNECTED-COMPONENTS(G); edges are pairs {u, v}. */
    public ConnectedComponents(List<T> vertices, List<List<T>> edges) {
        this.vertices = new ArrayList<>(vertices);
        for (T v : vertices) makeSet(v);
        for (List<T> e : edges) {
            if (!findSet(e.get(0)).equals(findSet(e.get(1)))) { union(e.get(0), e.get(1)); unions++; }
        }
    }

    /** CLRS SAME-COMPONENT(u, v). */
    public boolean sameComponent(T u, T v) { return findSet(u).equals(findSet(v)); }

    public List<List<T>> groups() {
        Map<T, List<T>> g = new LinkedHashMap<>();
        for (T v : vertices) g.computeIfAbsent(findSet(v), k -> new ArrayList<>()).add(v);
        List<List<T>> out = new ArrayList<>(g.values());
        out.sort(Comparator.comparingInt((List<T> c) -> -c.size()).thenComparingInt(c -> vertices.indexOf(c.get(0))));
        return out;
    }

    /** Accounts in order of first appearance; edges link consecutive accounts on the same device. */
    static List<List<String>> load(Path csv, List<String> accountsOut) throws IOException {
        Map<String, List<String>> byDevice = new LinkedHashMap<>();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",");
            if (!accountsOut.contains(f[1])) accountsOut.add(f[1]);
            byDevice.computeIfAbsent(f[0], k -> new ArrayList<>()).add(f[1]);
        }
        List<List<String>> edges = new ArrayList<>();
        for (List<String> accs : byDevice.values())
            for (int k = 0; k + 1 < accs.size(); k++) edges.add(List.of(accs.get(k), accs.get(k + 1)));
        return edges;
    }

    static String fmt(List<List<String>> groups) {
        StringBuilder sb = new StringBuilder();
        for (List<String> g : groups) sb.append(sb.length() > 0 ? "  " : "").append("{").append(String.join(", ", g)).append("}");
        return sb.toString();
    }

    public static final int RING_MIN = 3;

    public static void main(String[] args) throws IOException {
        List<String> accs = new ArrayList<>();
        List<List<String>> edges = load(Path.of(args.length > 0 ? args[0] : "../data/device_logins.csv"), accs);
        ConnectedComponents<String> cc = new ConnectedComponents<>(accs, edges);
        List<List<String>> groups = cc.groups();
        long rings = groups.stream().filter(g -> g.size() >= RING_MIN).count();
        System.out.println("Accounts: " + accs.size() + "  Shared-device links: " + edges.size() + "  Unions: "
                + cc.unions + "  Components: " + groups.size());
        System.out.println("Components: " + fmt(groups));
        System.out.println("Suspected rings (>= " + RING_MIN + " accounts): " + rings + "  SAME-COMPONENT(A1, A3): "
                + (cc.sameComponent("A1", "A3") ? "True" : "False") + "  SAME-COMPONENT(A2, A8): "
                + (cc.sameComponent("A2", "A8") ? "True" : "False"));
    }
}
