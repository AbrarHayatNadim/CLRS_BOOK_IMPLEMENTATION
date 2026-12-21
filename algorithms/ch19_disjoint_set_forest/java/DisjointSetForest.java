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
 * Disjoint-set forest (CLRS 4th ed., Section 19.3) for entity resolution: merge customer records
 * that share an email or phone number. Union by rank + path compression: O(m alpha(n)).
 *
 * Run: javac DisjointSetForest.java && java DisjointSetForest ../data/customer_records.csv
 */
public final class DisjointSetForest<T> {
    final Map<T, T> p = new LinkedHashMap<>();
    final Map<T, Integer> rank = new HashMap<>();
    int links, compressed;

    /** CLRS MAKE-SET(x). */
    public void makeSet(T x) {
        if (p.containsKey(x)) throw new IllegalArgumentException(x + " already in a set");
        p.put(x, x);
        rank.put(x, 0);
    }

    /** CLRS FIND-SET(x) with path compression (two passes instead of recursion). */
    public T findSet(T x) {
        if (!p.containsKey(x)) throw new IllegalArgumentException("unknown " + x);
        T root = x;
        while (!p.get(root).equals(root)) root = p.get(root);
        T y = x;
        while (!y.equals(root)) {
            T next = p.get(y);
            if (!next.equals(root)) { p.put(y, root); compressed++; }
            y = next;
        }
        return root;
    }

    /** CLRS LINK(x, y) on two roots: union by rank. */
    void link(T x, T y) {
        if (x.equals(y)) return;
        links++;
        if (rank.get(x) > rank.get(y)) p.put(y, x);
        else {
            p.put(x, y);
            if (rank.get(x).equals(rank.get(y))) rank.put(y, rank.get(y) + 1);
        }
    }

    /** CLRS UNION(x, y); false if x and y were already in the same set. */
    public boolean union(T x, T y) {
        T rx = findSet(x), ry = findSet(y);
        if (rx.equals(ry)) return false;
        link(rx, ry);
        return true;
    }

    public List<List<T>> groups() {
        Map<T, List<T>> g = new LinkedHashMap<>();
        for (T x : new ArrayList<>(p.keySet())) g.computeIfAbsent(findSet(x), k -> new ArrayList<>()).add(x);
        List<List<T>> out = new ArrayList<>(g.values());
        out.sort(Comparator.comparingInt((List<T> l) -> -l.size()).thenComparing(l -> l.get(0).toString()));
        return out;
    }

    public int maxRank() { return rank.values().stream().mapToInt(Integer::intValue).max().orElse(0); }

    /** Rows {record, source, email, phone}. */
    static List<String[]> load(Path csv) throws IOException {
        List<String[]> out = new ArrayList<>();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) if (!line.isBlank()) out.add(line.split(",", -1));
        return out;
    }

    /** MAKE-SET every record, then UNION each record with the first earlier record sharing a contact. */
    static DisjointSetForest<String> resolve(List<String[]> recs, List<String[]> unionsOut) {
        DisjointSetForest<String> ds = new DisjointSetForest<>();
        for (String[] r : recs) ds.makeSet(r[0]);
        Map<String, String> first = new HashMap<>();
        for (String[] r : recs) {
            for (String key : new String[] { "email:" + r[2], "phone:" + r[3] }) {
                String owner = first.putIfAbsent(key, r[0]);
                if (owner != null) {
                    unionsOut.add(new String[] { r[0], owner });
                    ds.union(r[0], owner);
                }
            }
        }
        return ds;
    }

    static String fmt(List<List<String>> groups) {
        StringBuilder sb = new StringBuilder();
        for (List<String> g : groups) sb.append(sb.length() > 0 ? "  " : "").append("{").append(String.join(", ", g)).append("}");
        return sb.toString();
    }

    public static void main(String[] args) throws IOException {
        List<String[]> recs = load(Path.of(args.length > 0 ? args[0] : "../data/customer_records.csv"));
        List<String[]> unions = new ArrayList<>();
        DisjointSetForest<String> ds = resolve(recs, unions);
        int links = ds.links, compressed = ds.compressed, maxRank = ds.maxRank();
        List<List<String>> groups = ds.groups();
        System.out.println("Records: " + recs.size() + "  Shared-contact links: " + unions.size()
                + "  Distinct customers: " + groups.size());
        System.out.println("Customers: " + fmt(groups));
        System.out.println("Links: " + links + "  Pointers compressed: " + compressed + "  Max rank: " + maxRank);
    }
}
