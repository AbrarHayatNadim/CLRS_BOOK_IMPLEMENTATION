import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java IntervalTreeTest */
public final class IntervalTreeTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    public static void main(String[] args) throws Exception {
        IntervalTree e = new IntervalTree();
        check(e.check() == 0 && e.intervalSearch(new IntervalTree.Interval(1, 2, "")) == null, "empty");
        IntervalTree.Node n = e.insert(new IntervalTree.Interval(5, 9, "a"));
        check(e.intervalSearch(new IntervalTree.Interval(9, 12, "")) == n, "closed endpoints touch");
        check(e.intervalSearch(new IntervalTree.Interval(10, 12, "")) == null, "no overlap");
        e.delete(n);
        check(e.root == e.nil && e.check() == 0, "delete single");

        Random rng = new Random(43);
        for (int trial = 0; trial < 30; trial++) {
            IntervalTree t = new IntervalTree();
            List<IntervalTree.Interval> ref = new ArrayList<>();
            int ops = rng.nextInt(201);
            boolean ok = true;
            for (int k = 0; k < ops; k++) {
                if (!ref.isEmpty() && rng.nextDouble() < 0.4) {
                    IntervalTree.Interval iv = ref.get(rng.nextInt(ref.size()));
                    t.delete(t.find(iv));
                    ref.remove(iv);
                } else {
                    int lo = rng.nextInt(501);
                    IntervalTree.Interval iv = new IntervalTree.Interval(lo, lo + rng.nextInt(61), trial + "-" + k);
                    t.insert(iv);
                    ref.add(iv);
                }
                int mx = Integer.MIN_VALUE;
                for (IntervalTree.Interval iv : ref) mx = Math.max(mx, iv.high());
                ok &= t.check() >= 0 && (ref.isEmpty() || t.root.max == mx);   // after every operation
            }
            check(ok, "invariants trial " + trial);
            boolean q = true;
            for (int k = 0; k < 50; k++) {
                int lo = rng.nextInt(571) - 10;
                IntervalTree.Interval s = new IntervalTree.Interval(lo, lo + rng.nextInt(41), "q");
                List<IntervalTree.Interval> brute = new ArrayList<>();
                for (IntervalTree.Interval iv : ref) if (iv.overlaps(s)) brute.add(iv);
                IntervalTree.Node hit = t.intervalSearch(s);
                q &= brute.isEmpty() ? hit == null : hit != null && hit.in.overlaps(s);
                List<IntervalTree.Interval> all = t.intervalSearchAll(s);
                q &= all.size() == brute.size() && all.containsAll(brute);
            }
            check(q, "queries vs brute force trial " + trial);
        }

        IntervalTree t = new IntervalTree();
        List<String> out = IntervalTree.run(IntervalTree.load(Path.of("../data/bookings.csv")), t);
        check(out.equals(List.of(
                "Bookings: 8  Height: 3  Root max: 17:00",
                "IT maintenance 12:50-13:10: clashes with Lunch & learn 12:30-13:15 (visited 3 nodes)",
                "Ad-hoc call 13:20-13:50: free (visited 4 nodes)",
                "Fire drill 10:20-10:40 affects: Credit committee 09:00-10:30, Client pitch 10:15-11:00",
                "After cancelling Lunch & learn: IT maintenance 12:50-13:10 free (visited 3 nodes)")), "meeting rooms output");
        check(t.check() > 0, "meeting rooms invariants");
        System.out.println("All " + passed + " checks passed.");
    }
}
