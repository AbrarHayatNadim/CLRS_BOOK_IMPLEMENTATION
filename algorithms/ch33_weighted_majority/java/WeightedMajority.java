import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

/**
 * WEIGHTED-MAJORITY / multiplicative weights (CLRS 4th ed., Section 33.2): combine four analysts' daily up/down
 * calls on the FBM KLCI. Predict with the heavier side (ties: up); multiply each wrong expert's weight by (1 - gamma).
 * Mistakes are at most 2(1 + gamma) m* + 2 ln n / gamma for 0 < gamma <= 1/2.
 *
 * Run: javac WeightedMajority.java && java WeightedMajority ../data/klci_calls.csv
 */
public final class WeightedMajority {
    private WeightedMajority() { }

    public static final class Result {
        public String predictions;
        public int mistakes;
        public int[] expertMistakes;
        public double[] weights;
    }

    public static Result run(String[] calls, String outcomes, double gamma) {
        if (!(gamma > 0 && gamma <= 0.5)) throw new IllegalArgumentException("gamma must be in (0, 1/2]");
        int n = calls.length, T = outcomes.length();
        double[] w = new double[n];
        Arrays.fill(w, 1.0);
        int[] em = new int[n];
        StringBuilder preds = new StringBuilder();
        int m = 0;
        for (int t = 0; t < T; t++) {
            double up = 0.0, down = 0.0;
            for (int i = 0; i < n; i++) {
                if (calls[i].charAt(t) == 'U') up += w[i]; else down += w[i];
            }
            char o = up >= down ? 'U' : 'D';
            preds.append(o);
            char r = outcomes.charAt(t);
            if (o != r) m++;
            for (int i = 0; i < n; i++)
                if (calls[i].charAt(t) != r) { w[i] = w[i] * (1.0 - gamma); em[i]++; }
        }
        Result res = new Result();
        res.predictions = preds.toString();
        res.mistakes = m;
        res.expertMistakes = em;
        res.weights = w;
        return res;
    }

    public static double mistakeBound(int best, int n, double gamma) {
        return 2.0 * (1.0 + gamma) * best + 2.0 * Math.log(n) / gamma;
    }

    public record Data(List<String> names, String[] calls, String outcomes) { }

    static Data load(Path csv) throws IOException {
        List<String> lines = new ArrayList<>();
        for (String l : Files.readAllLines(csv)) if (!l.isBlank()) lines.add(l);
        String[] head = lines.get(0).split(",");
        List<String> names = Arrays.asList(head).subList(2, head.length);
        StringBuilder out = new StringBuilder();
        StringBuilder[] c = new StringBuilder[names.size()];
        for (int i = 0; i < c.length; i++) c[i] = new StringBuilder();
        for (String l : lines.subList(1, lines.size())) {
            String[] f = l.split(",");
            out.append(f[1]);
            for (int i = 0; i < c.length; i++) c[i].append(f[2 + i]);
        }
        String[] calls = new String[c.length];
        for (int i = 0; i < c.length; i++) calls[i] = c[i].toString();
        return new Data(names, calls, out.toString());
    }

    static final double GAMMA = 0.25;

    public static void main(String[] args) throws IOException {
        Data d = load(Path.of(args.length > 0 ? args[0] : "../data/klci_calls.csv"));
        Result r = run(d.calls(), d.outcomes(), GAMMA);
        System.out.println("actual:      " + d.outcomes());
        System.out.println("predictions: " + r.predictions);
        int best = Integer.MAX_VALUE;
        for (int i = 0; i < d.names().size(); i++) {
            System.out.println(d.names().get(i) + ": mistakes " + r.expertMistakes[i] + ", final weight "
                    + String.format("%.6f", r.weights[i]));
            best = Math.min(best, r.expertMistakes[i]);
        }
        System.out.println("weighted majority: " + r.mistakes + " mistakes; best expert " + best + "; bound "
                + String.format("%.2f", mistakeBound(best, d.names().size(), GAMMA)));
    }
}
