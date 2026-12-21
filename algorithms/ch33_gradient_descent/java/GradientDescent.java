import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Function;

/**
 * Gradient descent (CLRS 4th ed., Section 33.3): fit a credit-risk line, default rate versus card utilisation,
 * by minimising the mean squared error f(w, b) = (1/m) sum (b + w x_i - y_i)^2 with x = (utilisation - mean) / 10.
 * GRADIENT-DESCENT returns the average iterate (as in CLRS); the last iterate is reported too.
 *
 * Run: javac GradientDescent.java && java GradientDescent ../data/utilisation_defaults.csv
 */
public final class GradientDescent {
    private GradientDescent() { }

    /** Called before each step with t, the point (w, b) and the gradient. */
    public interface Hook { void step(int t, double[] p, double[] g); }

    public static double loss(double[] p, double[] x, double[] y) {
        double s = 0.0;
        for (int i = 0; i < x.length; i++) { double r = p[1] + p[0] * x[i] - y[i]; s += r * r; }
        return s / x.length;
    }

    public static double[] gradient(double[] p, double[] x, double[] y) {
        double gw = 0.0, gb = 0.0;
        for (int i = 0; i < x.length; i++) { double r = p[1] + p[0] * x[i] - y[i]; gw += r * x[i]; gb += r; }
        int m = x.length;
        return new double[] { 2.0 * gw / m, 2.0 * gb / m };
    }

    /** CLRS GRADIENT-DESCENT. Returns {avg_w, avg_b, last_w, last_b}. */
    public static double[] gradientDescent(Function<double[], double[]> grad, double[] x0, double gamma, int T, Hook hook) {
        if (T < 1) throw new IllegalArgumentException("T must be at least 1");
        double sw = 0.0, sb = 0.0, w = x0[0], b = x0[1];
        for (int t = 0; t < T; t++) {
            sw += w;
            sb += b;
            double[] g = grad.apply(new double[] { w, b });
            if (hook != null) hook.step(t, new double[] { w, b }, g);
            w = w - gamma * g[0];
            b = b - gamma * g[1];
        }
        return new double[] { sw / T, sb / T, w, b };
    }

    public static double[] closedForm(double[] x, double[] y) {
        int m = x.length;
        double xs = 0, ys = 0;
        for (double v : x) xs += v;
        for (double v : y) ys += v;
        double xm = xs / m, ym = ys / m, sxy = 0, sxx = 0;
        for (int i = 0; i < m; i++) sxy += (x[i] - xm) * (y[i] - ym);
        for (int i = 0; i < m; i++) sxx += (x[i] - xm) * (x[i] - xm);
        double w = sxy / sxx;
        return new double[] { w, ym - w * xm };
    }

    public record Data(List<String> names, double[] util, double[] y, double xbar, double[] x) { }

    static Data load(Path csv) throws IOException {
        List<String> names = new ArrayList<>();
        List<double[]> rows = new ArrayList<>();
        List<String> lines = Files.readAllLines(csv);
        for (String l : lines.subList(1, lines.size())) {
            if (l.isBlank()) continue;
            String[] f = l.split(",");
            names.add(f[0]);
            rows.add(new double[] { Double.parseDouble(f[1]), Double.parseDouble(f[2]) });
        }
        int m = rows.size();
        double[] util = new double[m], y = new double[m], x = new double[m];
        double s = 0;
        for (int i = 0; i < m; i++) { util[i] = rows.get(i)[0]; y[i] = rows.get(i)[1]; s += util[i]; }
        double xbar = s / m;
        for (int i = 0; i < m; i++) x[i] = (util[i] - xbar) / 10.0;
        return new Data(names, util, y, xbar, x);
    }

    static final double GAMMA = 0.05;
    static final int T = 80;

    public static void main(String[] args) throws IOException {
        Data d = load(Path.of(args.length > 0 ? args[0] : "../data/utilisation_defaults.csv"));
        Map<Integer, Double> losses = new LinkedHashMap<>();
        double[] r = gradientDescent(p -> gradient(p, d.x(), d.y()), new double[] { 0.0, 0.0 }, GAMMA, T, (t, p, g) -> {
            if (t == 0 || t == 1 || t == 5 || t == 10 || t == 20 || t == 40 || t == T - 1) losses.put(t, loss(p, d.x(), d.y()));
        });
        double[] avg = { r[0], r[1] }, last = { r[2], r[3] }, cf = closedForm(d.x(), d.y());
        System.out.println(String.format("gamma %s, T %d, mean utilisation %.1f%%", GAMMA, T, d.xbar()));
        List<String> parts = new ArrayList<>();
        for (Map.Entry<Integer, Double> e : losses.entrySet()) parts.add(e.getKey() + ":" + String.format("%.6f", e.getValue()));
        System.out.println("loss at t: " + String.join("  ", parts));
        System.out.println(String.format("last iterate: w %.6f  b %.6f  loss %.6f", last[0], last[1], loss(last, d.x(), d.y())));
        System.out.println(String.format("average iterate (CLRS output): w %.6f  b %.6f  loss %.6f", avg[0], avg[1], loss(avg, d.x(), d.y())));
        System.out.println(String.format("closed form: w %.6f  b %.6f  loss %.6f", cf[0], cf[1], loss(cf, d.x(), d.y())));
        System.out.println(String.format("model: default rate = %.4f + %.4f x (utilisation - %.0f) / 10", last[1], last[0], d.xbar()));
    }
}
