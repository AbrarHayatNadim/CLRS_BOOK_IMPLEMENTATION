import java.nio.file.Path;
import java.util.Arrays;
import java.util.Comparator;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java CountingSortTest */
public final class CountingSortTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    public static void main(String[] args) throws Exception {
        check(CountingSort.sort(new Integer[0], 3, x -> x).length == 0, "empty");
        check(Arrays.equals(CountingSort.sort(new Integer[] { 2 }, 3, x -> x), new Integer[] { 2 }), "one item");
        check(Arrays.equals(CountingSort.sort(new Integer[] { 3, 0, 3, 1 }, 3, x -> x), new Integer[] { 0, 1, 3, 3 }), "duplicates");
        boolean threw = false;
        try { CountingSort.sort(new Integer[] { 1, 7 }, 5, x -> x); } catch (IllegalArgumentException e) { threw = true; }
        check(threw, "rejects out-of-range key");

        Random rng = new Random(13);
        for (int n = 0; n < 80; n++) {
            int k = rng.nextInt(13);
            Integer[] a = new Integer[n];
            for (int i = 0; i < n; i++) a[i] = rng.nextInt(k + 1);
            Integer[] e = a.clone(); Arrays.sort(e);
            check(Arrays.equals(CountingSort.sort(a, k, x -> x), e), "random n=" + n);
        }
        int[][] pairs = new int[60][];
        for (int i = 0; i < 60; i++) pairs[i] = new int[] { rng.nextInt(5), i };
        int[][] b = CountingSort.sort(pairs, 4, p -> p[0]);
        int[][] ref = pairs.clone();
        Arrays.sort(ref, Comparator.comparingInt(p -> p[0]));   // object sort is stable in Java
        boolean same = true;
        for (int i = 0; i < 60; i++) same &= b[i] == ref[i];
        check(same, "stable: ties keep arrival order");

        CountingSort.Application[] apps = CountingSort.load(Path.of("../data/loan_queue.csv")).toArray(new CountingSort.Application[0]);
        CountingSort.Application[] out = CountingSort.sort(apps, CountingSort.MAX_GRADE, CountingSort.Application::grade);
        check(String.join(",", Arrays.stream(out).map(CountingSort.Application::id).toList())
                .equals("L05,L02,L04,L09,L06,L10,L01,L07,L03,L08"), "loan work order");
        check(apps[0].id().equals("L01"), "input untouched");
        System.out.println("All " + passed + " checks passed.");
    }
}
