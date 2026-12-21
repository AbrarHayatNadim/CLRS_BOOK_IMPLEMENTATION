import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.StringJoiner;

/**
 * Hopcroft-Karp algorithm (CLRS 4th ed., Section 25.1): assign students to project slots they applied for.
 * Each phase finds a maximal set of vertex-disjoint shortest augmenting paths (BFS layers in G_M from the
 * free L vertices, then DFS in H^T from the free R vertices of the last layer) and flips them all. O(E sqrt V).
 *
 * Shared conventions with the Python version: BFS starts from free L vertices in index order and scans each
 * L vertex's neighbours in file order; the DFS starts from free R vertices of layer q in index order and tries
 * predecessors l in index order. Vertices are numbered by first appearance in the file.
 *
 * Run: javac HopcroftKarp.java && java HopcroftKarp ../data/applications.csv
 */
public final class HopcroftKarp {
    static final int NIL = -1, INF = Integer.MAX_VALUE;

    /** Matching (pairs (l, r) sorted by l) and phases (each a list of paths [l0, r0, l1, r1, ..., rk]). */
    public record Result(List<int[]> matching, List<List<int[]>> phases) { }

    public record Instance(List<String> students, List<String> projects, List<int[]> pairs) { }

    private HopcroftKarp() { }

    /** One phase: a maximal set of vertex-disjoint shortest augmenting paths (empty if none). */
    static List<int[]> findPaths(int nl, int nr, List<List<Integer>> adj, int[] mateL, int[] mateR) {
        int[] layerL = new int[nl], layerR = new int[nr];
        Arrays.fill(layerL, INF);
        Arrays.fill(layerR, INF);
        ArrayDeque<Integer> q = new ArrayDeque<>();
        for (int l = 0; l < nl; l++) if (mateL[l] == NIL) { layerL[l] = 0; q.add(l); }
        int found = INF;
        while (!q.isEmpty()) {
            int l = q.poll();
            if ((long) layerL[l] + 1 > found) break;               // do not grow layers past q
            for (int r : adj.get(l)) {
                if (mateL[l] == r || layerR[r] != INF) continue;  // unmatched edges L -> R, new vertices only
                layerR[r] = layerL[l] + 1;
                if (mateR[r] == NIL) found = Math.min(found, layerR[r]);
                else if (found == INF) { int l2 = mateR[r]; layerL[l2] = layerR[r] + 1; q.add(l2); }
            }
        }
        List<int[]> paths = new ArrayList<>();
        if (found == INF) return paths;
        List<List<Integer>> preds = new ArrayList<>();
        for (int r = 0; r < nr; r++) preds.add(new ArrayList<>());
        for (int l = 0; l < nl; l++)                                 // predecessors in H, l in index order
            for (int r : adj.get(l))
                if (mateL[l] != r && layerL[l] != INF && layerR[r] == layerL[l] + 1) preds.get(r).add(l);
        boolean[] usedL = new boolean[nl], usedR = new boolean[nr];
        for (int r = 0; r < nr; r++)
            if (mateR[r] == NIL && layerR[r] == found && !usedR[r]) {
                List<Integer> p = dfsR(r, preds, mateL, layerL, layerR, usedL, usedR);
                if (p != null) paths.add(p.stream().mapToInt(Integer::intValue).toArray());
            }
        return paths;
    }

    /** DFS in H^T from r back to a free L vertex in layer 0; returns [l0, r0, ..., l, r] or null. */
    static List<Integer> dfsR(int r, List<List<Integer>> preds, int[] mateL, int[] layerL, int[] layerR,
                              boolean[] usedL, boolean[] usedR) {
        usedR[r] = true;
        for (int l : preds.get(r)) {
            if (usedL[l]) continue;
            usedL[l] = true;
            if (layerL[l] == 0) return new ArrayList<>(List.of(l, r));
            int r2 = mateL[l];
            if (!usedR[r2] && layerR[r2] == layerL[l] - 1) {
                List<Integer> tail = dfsR(r2, preds, mateL, layerL, layerR, usedL, usedR);
                if (tail != null) { tail.add(l); tail.add(r); return tail; }
            }
        }
        return null;
    }

    /** CLRS HOPCROFT-KARP. */
    public static Result hopcroftKarp(int nl, int nr, List<int[]> pairs) {
        List<List<Integer>> adj = new ArrayList<>();
        for (int l = 0; l < nl; l++) adj.add(new ArrayList<>());
        for (int[] p : pairs) if (!adj.get(p[0]).contains(p[1])) adj.get(p[0]).add(p[1]);
        int[] mateL = new int[nl], mateR = new int[nr];
        Arrays.fill(mateL, NIL);
        Arrays.fill(mateR, NIL);
        List<List<int[]>> phases = new ArrayList<>();
        while (true) {
            List<int[]> paths = findPaths(nl, nr, adj, mateL, mateR);
            if (paths.isEmpty()) break;
            for (int[] p : paths)                                    // M = M xor (P1 u ... u Pk)
                for (int k = 0; k < p.length; k += 2) { mateL[p[k]] = p[k + 1]; mateR[p[k + 1]] = p[k]; }
            phases.add(paths);
        }
        List<int[]> m = new ArrayList<>();
        for (int l = 0; l < nl; l++) if (mateL[l] != NIL) m.add(new int[] { l, mateL[l] });
        return new Result(m, phases);
    }

    static Instance load(Path csv) throws IOException {
        List<String> lines = Files.readAllLines(csv);
        Map<String, Integer> si = new LinkedHashMap<>(), pi = new LinkedHashMap<>();
        List<int[]> pairs = new ArrayList<>();
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] x = line.split(",");
            si.putIfAbsent(x[0].trim(), si.size());
            pi.putIfAbsent(x[1].trim(), pi.size());
            pairs.add(new int[] { si.get(x[0].trim()), pi.get(x[1].trim()) });
        }
        return new Instance(new ArrayList<>(si.keySet()), new ArrayList<>(pi.keySet()), pairs);
    }

    public static void main(String[] args) throws IOException {
        Instance in = load(Path.of(args.length > 0 ? args[0] : "../data/applications.csv"));
        Result res = hopcroftKarp(in.students().size(), in.projects().size(), in.pairs());
        int k = 1;
        for (List<int[]> paths : res.phases()) {
            StringJoiner all = new StringJoiner("; ");
            for (int[] p : paths) {
                StringJoiner one = new StringJoiner("-");
                for (int i = 0; i < p.length; i++) one.add(i % 2 == 0 ? in.students().get(p[i]) : in.projects().get(p[i]));
                all.add(one.toString());
            }
            System.out.println("Phase " + k++ + ": " + paths.size() + " path(s) of length " + (paths.get(0).length - 1) + ": " + all);
        }
        StringJoiner m = new StringJoiner(", ");
        for (int[] e : res.matching()) m.add(in.students().get(e[0]) + "->" + in.projects().get(e[1]));
        System.out.println("Matching: " + m);
        System.out.println("Students placed: " + res.matching().size() + " of " + in.students().size() + "  Phases: " + res.phases().size());
    }
}
