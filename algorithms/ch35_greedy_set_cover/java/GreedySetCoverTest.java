import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Random;
import java.util.Set;

/** Dependency-free tests. Run: javac *.java && java GreedySetCoverTest */
public final class GreedySetCoverTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    public static void main(String[] args) throws Exception {
        check(GreedySetCover.greedySetCover(new HashSet<String>(), new ArrayList<>()).isEmpty(), "empty universe");
        check(GreedySetCover.greedySetCover(Set.of("a", "b"), List.of(Set.of("a"), Set.of("a", "b"), Set.of("a", "b")))
                .equals(List.of(1)), "tie goes to first");
        boolean threw = false;
        try { GreedySetCover.greedySetCover(Set.of("a", "z"), List.of(Set.of("a"))); } catch (IllegalArgumentException e) { threw = true; }
        check(threw, "uncoverable universe");
        Random rng = new Random(353);
        for (int t = 0; t < 300; t++) {
            int nx = 1 + rng.nextInt(10), m = 1 + rng.nextInt(8);
            Set<Integer> x = new HashSet<>();
            for (int i = 0; i < nx; i++) x.add(i);
            List<Set<Integer>> f = new ArrayList<>();
            for (int k = 0; k < m; k++) {
                Set<Integer> s = new HashSet<>();
                double p = rng.nextDouble();
                for (int i = 0; i < nx; i++) if (rng.nextDouble() < p) s.add(i);
                f.add(s);
            }
            for (int i = 0; i < nx; i++) f.get(rng.nextInt(m)).add(i);     // a cover exists
            List<Integer> c = GreedySetCover.greedySetCover(x, f), opt = GreedySetCover.optimalSetCover(x, f);
            int d = 0;
            for (Set<Integer> s : f) d = Math.max(d, s.size());
            check(GreedySetCover.covers(x, f, c) && GreedySetCover.covers(x, f, opt), "valid covers t=" + t);
            check(opt.size() <= c.size(), "optimum no larger t=" + t);
            check(c.size() <= GreedySetCover.harmonic(d) * opt.size() + 1e-9, "H(d) bound t=" + t);
        }
        GreedySetCover.Instance in = GreedySetCover.load(Path.of("../data/suppliers.csv"));
        Set<String> x = new HashSet<>(in.parts());
        check(x.size() == 12, "12 parts");
        check(GreedySetCover.join(in.names(), GreedySetCover.greedySetCover(x, in.family()))
                .equals("Johor Mega Distribution, Ipoh Electro, Penang Parts"), "greedy suppliers");
        check(GreedySetCover.join(in.names(), GreedySetCover.optimalSetCover(x, in.family()))
                .equals("Penang Parts, KL Tech Supply"), "optimal suppliers");
        System.out.println("All " + passed + " checks passed.");
    }
}
