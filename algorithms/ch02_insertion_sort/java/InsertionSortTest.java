import java.nio.file.Path;
import java.util.Arrays;
import java.util.Comparator;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java InsertionSortTest */
public final class InsertionSortTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    public static void main(String[] args) throws Exception {
        Random rng = new Random(1);
        for (int n = 0; n < 60; n++) {
            Integer[] a = new Integer[n];
            for (int i = 0; i < n; i++) a[i] = rng.nextInt(19) - 9;
            Integer[] b = a.clone(), e = a.clone();
            InsertionSort.sort(b, Comparator.naturalOrder());
            Arrays.sort(e);
            check(Arrays.equals(b, e), "random n=" + n);
        }
        String[] st = { "1a", "0b", "1c" };
        InsertionSort.sort(st, Comparator.comparing(x -> x.charAt(0)));
        check(Arrays.equals(st, new String[] { "0b", "1a", "1c" }), "stable");
        InsertionSort.Quote[] q = InsertionSort.load(Path.of("../data/watchlist.csv")).toArray(new InsertionSort.Quote[0]);
        InsertionSort.Stats s = InsertionSort.sort(q, Comparator.comparingDouble(InsertionSort.Quote::changePct).reversed());
        check(String.join(",", Arrays.stream(q).map(InsertionSort.Quote::ticker).toList())
                .equals("AXIATA,TENAGA,CIMB,MAYBANK,IHH,PCHEM,GENTING"), "watchlist order");
        check(s.comparisons == 14 && s.shifts == 10, "watchlist counts");
        System.out.println("All " + passed + " checks passed.");
    }
}
