import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Comparator;
import java.util.List;

/**
 * Merge sort (CLRS 4th ed., Section 2.3) applied to a real problem:
 * putting a day's bank transactions, received out of order from several
 * branches, into time order for reconciliation.
 *
 * Follows the book's MERGE-SORT and MERGE procedures (inclusive bounds p..r),
 * is stable (ties keep arrival order) and counts comparisons and
 * inversions (CLRS Problem 2-4).
 *
 * Run:  javac MergeSort.java && java MergeSort ../data/transactions.csv
 */
public final class MergeSort {

    /** One transaction from a branch feed. Time is "HH:MM", so string order = time order. */
    public record Transaction(String id, String time, double amount, String branch) { }

    /** Counters filled in during a sort. */
    public static final class Stats {
        public long comparisons;
        public long inversions;
    }

    private MergeSort() { }

    /** CLRS MERGE(A, p, q, r): merge sorted A[p..q] and A[q+1..r]. */
    static <T> void merge(T[] a, int p, int q, int r, Comparator<? super T> cmp, Stats s) {
        T[] left = Arrays.copyOfRange(a, p, q + 1);
        T[] right = Arrays.copyOfRange(a, q + 1, r + 1);
        int i = 0, j = 0, k = p;
        while (i < left.length && j < right.length) {
            s.comparisons++;
            if (cmp.compare(left[i], right[j]) <= 0) {   // "<=" keeps ties in arrival order
                a[k++] = left[i++];
            } else {
                a[k++] = right[j++];
                s.inversions += left.length - i;          // right[j] overtakes all remaining left items
            }
        }
        while (i < left.length) a[k++] = left[i++];
        while (j < right.length) a[k++] = right[j++];
    }

    /** CLRS MERGE-SORT(A, p, r). */
    static <T> void mergeSort(T[] a, int p, int r, Comparator<? super T> cmp, Stats s) {
        if (p >= r) return;                 // zero or one element
        int q = (p + r) >>> 1;              // DIVIDE (overflow-safe midpoint)
        mergeSort(a, p, q, cmp, s);         // CONQUER left
        mergeSort(a, q + 1, r, cmp, s);     // CONQUER right
        merge(a, p, q, r, cmp, s);          // COMBINE
    }

    /** Sorts the whole array in place and returns the counters. */
    public static <T> Stats sort(T[] a, Comparator<? super T> cmp) {
        Stats s = new Stats();
        mergeSort(a, 0, a.length - 1, cmp, s);
        return s;
    }

    static List<Transaction> load(Path csv) throws IOException {
        List<Transaction> out = new ArrayList<>();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",");
            out.add(new Transaction(f[0], f[1], Double.parseDouble(f[2]), f[3]));
        }
        return out;
    }

    public static void main(String[] args) throws IOException {
        Path csv = Path.of(args.length > 0 ? args[0] : "../data/transactions.csv");
        Transaction[] feed = load(csv).toArray(new Transaction[0]);
        Transaction[] ledger = feed.clone();
        Stats s = sort(ledger, Comparator.comparing(Transaction::time));

        StringBuilder before = new StringBuilder(), after = new StringBuilder();
        for (Transaction t : feed) before.append(t.time()).append(' ');
        for (Transaction t : ledger) after.append(t.time()).append(' ');
        System.out.println("Arrival order : " + before.toString().trim());
        System.out.println("Ledger order  : " + after.toString().trim());
        System.out.println("Comparisons   : " + s.comparisons);
        System.out.println("Inversions    : " + s.inversions + "  (pairs that arrived out of order)");
        for (Transaction t : ledger) {
            System.out.printf("  %s  %s  branch %s  $%,.2f%n", t.time(), t.id(), t.branch(), t.amount());
        }
    }
}
