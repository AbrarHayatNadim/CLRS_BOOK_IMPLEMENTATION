import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

/**
 * Activity selection (CLRS 4th ed., Section 15.1): book the largest number of
 * surgeries into one operating theatre. Intervals are half-open [start, finish).
 * Both RECURSIVE-ACTIVITY-SELECTOR and GREEDY-ACTIVITY-SELECTOR are provided;
 * they expect the activities sorted by finish time (ties: earlier start, then input order).
 *
 * Run: javac ActivitySelection.java && java ActivitySelection ../data/theatre_requests.csv
 */
public final class ActivitySelection {
    public record Activity(String id, String name, int start, int finish) { }

    private ActivitySelection() { }

    static int toMin(String hhmm) {
        String[] p = hhmm.split(":");
        return Integer.parseInt(p[0]) * 60 + Integer.parseInt(p[1]);
    }

    static String hhmm(int m) { return String.format("%02d:%02d", m / 60, m % 60); }

    /** CLRS precondition f_1 <= ... <= f_n; List.sort is stable, so equal keys keep input order. */
    public static List<Activity> sortByFinish(List<Activity> acts) {
        List<Activity> out = new ArrayList<>(acts);
        out.sort(Comparator.comparingInt(Activity::finish).thenComparingInt(Activity::start));
        return out;
    }

    /** CLRS: RECURSIVE-ACTIVITY-SELECTOR(s, f, k, n). 0-based; call with k = -1 (the fictitious a_0). */
    public static List<Integer> recursiveSelector(int[] s, int[] f, int k, int n) {
        long fk = k >= 0 ? f[k] : Long.MIN_VALUE;
        int m = k + 1;
        while (m < n && s[m] < fk) m++;            // find the first activity in S_k to finish
        List<Integer> out = new ArrayList<>();
        if (m < n) {
            out.add(m);
            out.addAll(recursiveSelector(s, f, m, n));
        }
        return out;
    }

    /** CLRS: GREEDY-ACTIVITY-SELECTOR(s, f, n). Returns 0-based indices of the chosen activities. */
    public static List<Integer> greedySelector(int[] s, int[] f) {
        List<Integer> a = new ArrayList<>();
        int n = s.length;
        if (n == 0) return a;
        a.add(0);                                  // CLRS: A = {a_1}
        int k = 0;
        for (int m = 1; m < n; m++) {              // CLRS: for m = 2 to n
            if (s[m] >= f[k]) {                    // a_m is compatible with the last choice
                a.add(m);
                k = m;
            }
        }
        return a;
    }

    public static List<Activity> solve(List<Activity> acts) {
        List<Activity> srt = sortByFinish(acts);
        int n = srt.size();
        int[] s = new int[n], f = new int[n];
        for (int i = 0; i < n; i++) { s[i] = srt.get(i).start(); f[i] = srt.get(i).finish(); }
        List<Activity> out = new ArrayList<>();
        for (int i : greedySelector(s, f)) out.add(srt.get(i));
        return out;
    }

    static List<Activity> load(Path csv) throws IOException {
        List<Activity> out = new ArrayList<>();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] p = line.split(",");
            out.add(new Activity(p[0], p[1], toMin(p[2]), toMin(p[3])));
        }
        return out;
    }

    public static void main(String[] args) throws IOException {
        List<Activity> acts = load(Path.of(args.length > 0 ? args[0] : "../data/theatre_requests.csv"));
        List<Activity> chosen = solve(acts);
        List<String> parts = new ArrayList<>();
        int used = 0;
        for (Activity a : chosen) {
            parts.add(a.id() + " " + a.name() + " " + hhmm(a.start()) + "-" + hhmm(a.finish()));
            used += a.finish() - a.start();
        }
        System.out.println("Booked: " + String.join(", ", parts));
        System.out.println("Surgeries booked: " + chosen.size() + " of " + acts.size() + "  Theatre minutes used: " + used);
    }
}
