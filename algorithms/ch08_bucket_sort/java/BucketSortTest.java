import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java BucketSortTest */
public final class BucketSortTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    static List<Double> sorted(List<Double> a) { List<Double> c = new ArrayList<>(a); Collections.sort(c); return c; }

    public static void main(String[] args) throws Exception {
        check(BucketSort.sort(List.<Double>of(), x -> x, new BucketSort.Stats()).isEmpty(), "empty");
        check(BucketSort.sort(List.of(0.5), x -> x, new BucketSort.Stats()).equals(List.of(0.5)), "one item");
        check(BucketSort.sort(List.of(0.2, 0.2, 0.1), x -> x, new BucketSort.Stats()).equals(List.of(0.1, 0.2, 0.2)), "duplicates");
        check(BucketSort.sort(List.of(0.0, 0.999), x -> x, new BucketSort.Stats()).equals(List.of(0.0, 0.999)), "range ends");
        boolean threw = false;
        try { BucketSort.sort(List.of(0.3, 1.0), x -> x, new BucketSort.Stats()); } catch (IllegalArgumentException e) { threw = true; }
        check(threw, "rejects key 1.0");

        Random rng = new Random(17);
        for (int n = 0; n < 80; n++) {
            List<Double> a = new ArrayList<>();
            for (int i = 0; i < n; i++) a.add(rng.nextDouble());
            check(BucketSort.sort(a, x -> x, new BucketSort.Stats()).equals(sorted(a)), "random n=" + n);
        }
        List<double[]> st = List.of(new double[] { 0.42, 0 }, new double[] { 0.41, 1 }, new double[] { 0.42, 2 });
        List<double[]> so = BucketSort.sort(st, p -> p[0], new BucketSort.Stats());
        check(so.get(0) == st.get(1) && so.get(1) == st.get(0) && so.get(2) == st.get(2), "stable");

        int n = 5000;
        List<Double> u = new ArrayList<>();
        for (int i = 0; i < n; i++) u.add(rng.nextDouble());
        BucketSort.Stats su = new BucketSort.Stats();
        BucketSort.sort(u, x -> x, su);
        check(su.comparisons < 2L * n, "uniform input: linear number of comparisons");

        List<Double> skew = new ArrayList<>();
        for (int i = 199; i >= 0; i--) skew.add(0.5 + i / 100000.0);
        BucketSort.Stats sk = new BucketSort.Stats();
        BucketSort.sort(skew, x -> x, sk);
        check(sk.largestBucket == 200 && sk.comparisons == 200L * 199 / 2, "skewed input degrades to Θ(n²)");

        List<BucketSort.Applicant> apps = BucketSort.load(Path.of("../data/risk_scores.csv"));
        BucketSort.Stats s = new BucketSort.Stats();
        List<BucketSort.Applicant> out = BucketSort.sort(apps, BucketSort.Applicant::score, s);
        check(String.join(",", out.stream().map(BucketSort.Applicant::id).toList()).equals("A02,A07,A04,A09,A05,A08,A01,A10,A03,A06"), "risk ranking");
        check(s.nonemptyBuckets == 7 && s.largestBucket == 3 && s.comparisons == 4, "bucket stats");
        System.out.println("All " + passed + " checks passed.");
    }
}
