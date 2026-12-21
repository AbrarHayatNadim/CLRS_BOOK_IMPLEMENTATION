import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

/**
 * k-means clustering with Lloyd's procedure (CLRS 4th ed., Section 33.1): segment credit-card customers
 * by monthly spending. Deterministic: initial centers are the first k points; distance ties go to the
 * lower-numbered center; a center with an empty cluster stays where it is.
 *
 * Run: javac KMeans.java && java KMeans ../data/customers.csv
 */
public final class KMeans {
    private KMeans() { }

    public static final class Result {
        public double[][] centers;
        public int[] assign;
        public int iterations;
        public double objective;
        public List<Double> history = new ArrayList<>();
    }

    static double sqdist(double[] p, double[] q) {
        double dx = p[0] - q[0], dy = p[1] - q[1];
        return dx * dx + dy * dy;
    }

    public static double objective(double[][] pts, double[][] centers, int[] assign) {
        double f = 0;
        for (int i = 0; i < pts.length; i++) f += sqdist(pts[i], centers[assign[i]]);
        return f;
    }

    public static Result kMeans(double[][] pts, int k, int maxIter) {
        if (k < 1 || k > pts.length) throw new IllegalArgumentException("need 1 <= k <= number of points");
        Result r = new Result();
        double[][] centers = new double[k][];
        for (int c = 0; c < k; c++) centers[c] = pts[c].clone();       // first k points
        int[] assign = new int[pts.length];
        java.util.Arrays.fill(assign, -1);
        int it = 0;
        while (it < maxIter) {
            it++;
            int changed = 0;
            for (int i = 0; i < pts.length; i++) {                         // assignment step
                int best = 0;
                double bd = sqdist(pts[i], centers[0]);
                for (int c = 1; c < k; c++) {
                    double d = sqdist(pts[i], centers[c]);
                    if (d < bd) { best = c; bd = d; }
                }
                if (assign[i] != best) { assign[i] = best; changed++; }
            }
            r.history.add(objective(pts, centers, assign));
            if (changed == 0) break;
            for (int c = 0; c < k; c++) {                                  // update step
                double sx = 0, sy = 0;
                int cnt = 0;
                for (int i = 0; i < pts.length; i++)
                    if (assign[i] == c) { sx += pts[i][0]; sy += pts[i][1]; cnt++; }
                if (cnt > 0) centers[c] = new double[] { sx / cnt, sy / cnt };
            }
        }
        r.centers = centers;
        r.assign = assign;
        r.iterations = it;
        r.objective = objective(pts, centers, assign);
        return r;
    }

    public record Data(List<String> names, double[][] pts) { }

    static Data load(Path csv) throws IOException {
        List<String> names = new ArrayList<>();
        List<double[]> pts = new ArrayList<>();
        List<String> lines = Files.readAllLines(csv);
        for (String l : lines.subList(1, lines.size())) {
            if (l.isBlank()) continue;
            String[] f = l.split(",");
            names.add(f[0]);
            pts.add(new double[] { Double.parseDouble(f[1]), Double.parseDouble(f[2]) });
        }
        return new Data(names, pts.toArray(new double[0][]));
    }

    public static void main(String[] args) throws IOException {
        Data d = load(Path.of(args.length > 0 ? args[0] : "../data/customers.csv"));
        Result r = kMeans(d.pts(), 3, 100);
        System.out.println("iterations: " + r.iterations);
        StringBuilder sb = new StringBuilder("objective by iteration:");
        for (double v : r.history) sb.append(' ').append(String.format("%.4f", v));
        System.out.println(sb);
        for (int c = 0; c < r.centers.length; c++) {
            List<String> mem = new ArrayList<>();
            for (int i = 0; i < r.assign.length; i++) if (r.assign[i] == c) mem.add(d.names().get(i));
            System.out.println(String.format("cluster %d: center (%.4f, %.4f)  size %d  ", c + 1, r.centers[c][0], r.centers[c][1],
                    mem.size()) + String.join(" ", mem));
        }
        System.out.println(String.format("final objective: %.4f", r.objective));
    }
}
