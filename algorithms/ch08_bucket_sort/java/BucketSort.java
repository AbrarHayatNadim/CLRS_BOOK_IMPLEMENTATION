import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.function.ToDoubleFunction;

/**
 * Bucket sort (CLRS 4th ed., Section 8.4): rank loan applicants by a model's
 * probability of default in [0, 1), lowest risk first, and flag scores >= 0.80.
 * n buckets, insertion sort inside each, then concatenate. Expected Θ(n) on uniform input.
 *
 * Run: javac BucketSort.java && java BucketSort ../data/risk_scores.csv
 */
public final class BucketSort {
    public record Applicant(String id, double score) { }

    public static final class Stats { public long comparisons; public int nonemptyBuckets, largestBucket; }

    public static final double REVIEW_THRESHOLD = 0.80;

    private BucketSort() { }

    /** CLRS INSERTION-SORT, used on each bucket. */
    static <T> void insertionSort(List<T> l, ToDoubleFunction<? super T> key, Stats s) {
        for (int i = 1; i < l.size(); i++) {
            T item = l.get(i);
            int j = i - 1;
            while (j >= 0) {
                s.comparisons++;
                if (key.applyAsDouble(l.get(j)) <= key.applyAsDouble(item)) break;
                l.set(j + 1, l.get(j));
                j--;
            }
            l.set(j + 1, item);
        }
    }

    /** CLRS BUCKET-SORT(A, n): keys in [0, 1); returns a new sorted list. */
    public static <T> List<T> sort(List<T> a, ToDoubleFunction<? super T> key, Stats s) {
        int n = a.size();
        List<List<T>> b = new ArrayList<>();
        for (int i = 0; i < n; i++) b.add(new ArrayList<>());
        for (T x : a) {
            double k = key.applyAsDouble(x);
            if (k < 0.0 || k >= 1.0) throw new IllegalArgumentException("key " + k + " outside [0, 1)");
            b.get((int) Math.floor(n * k)).add(x);       // bucket floor(n * A[i])
        }
        List<T> out = new ArrayList<>(n);
        for (List<T> bucket : b) {
            if (!bucket.isEmpty()) {
                s.nonemptyBuckets++;
                s.largestBucket = Math.max(s.largestBucket, bucket.size());
                insertionSort(bucket, key, s);
            }
            out.addAll(bucket);                          // concatenate in bucket order
        }
        return out;
    }

    static List<Applicant> load(Path csv) throws IOException {
        List<Applicant> out = new ArrayList<>();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",");
            out.add(new Applicant(f[0], Double.parseDouble(f[1])));
        }
        return out;
    }

    public static void main(String[] args) throws IOException {
        List<Applicant> apps = load(Path.of(args.length > 0 ? args[0] : "../data/risk_scores.csv"));
        Stats s = new Stats();
        List<Applicant> ranked = sort(apps, Applicant::score, s);
        List<String> r = new ArrayList<>(), review = new ArrayList<>();
        for (Applicant x : ranked) {
            r.add(String.format(Locale.ROOT, "%s %.2f", x.id(), x.score()));
            if (x.score() >= REVIEW_THRESHOLD) review.add(x.id());
        }
        System.out.println("Lowest to highest risk: " + String.join(", ", r));
        System.out.println("Manual review (score >= 0.80): " + String.join(", ", review));
        System.out.println("Buckets used: " + s.nonemptyBuckets + " of " + apps.size() + "  Largest bucket: " + s.largestBucket
                + "  Comparisons: " + s.comparisons);
    }
}
