import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.function.ToIntFunction;

/**
 * Counting sort (CLRS 4th ed., Section 8.2): order loan applications by risk grade
 * 0..5, best grade first, keeping arrival order within a grade (stable). Θ(n + k).
 *
 * Run: javac CountingSort.java && java CountingSort ../data/loan_queue.csv
 */
public final class CountingSort {
    public record Application(String id, int grade) { }

    public static final int MAX_GRADE = 5;

    private CountingSort() { }

    /** CLRS COUNTING-SORT(A, n, k): returns a new array; keys must lie in 0..k. */
    @SuppressWarnings("unchecked")
    public static <T> T[] sort(T[] a, int k, ToIntFunction<? super T> key) {
        int n = a.length;
        T[] b = (T[]) java.lang.reflect.Array.newInstance(a.getClass().getComponentType(), n);
        int[] c = new int[k + 1];
        for (T x : a) {                                   // count
            int kx = key.applyAsInt(x);
            if (kx < 0 || kx > k) throw new IllegalArgumentException("key " + kx + " outside 0.." + k);
            c[kx]++;
        }
        for (int i = 1; i <= k; i++) c[i] += c[i - 1];    // C[i] = number of keys <= i
        for (int j = n - 1; j >= 0; j--) {                // back to front: stable
            int kj = key.applyAsInt(a[j]);
            b[c[kj] - 1] = a[j];                          // 1-based B[C[A[j]]]
            c[kj]--;
        }
        return b;
    }

    static List<Application> load(Path csv) throws IOException {
        List<Application> out = new ArrayList<>();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",");
            out.add(new Application(f[0], Integer.parseInt(f[1])));
        }
        return out;
    }

    public static void main(String[] args) throws IOException {
        Application[] apps = load(Path.of(args.length > 0 ? args[0] : "../data/loan_queue.csv")).toArray(new Application[0]);
        int[] counts = new int[MAX_GRADE + 1];
        for (Application x : apps) counts[x.grade()]++;
        int[] running = counts.clone();
        for (int i = 1; i <= MAX_GRADE; i++) running[i] += running[i - 1];
        Application[] out = sort(apps, MAX_GRADE, Application::grade);
        List<String> s = new ArrayList<>();
        for (Application x : out) s.add(x.id() + "(" + x.grade() + ")");
        System.out.println("Applications per grade: " + Arrays.toString(counts));
        System.out.println("Running totals (last position of each grade): " + Arrays.toString(running));
        System.out.println("Work order: " + String.join(", ", s));
    }
}
