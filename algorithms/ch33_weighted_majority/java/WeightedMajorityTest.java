import java.nio.file.Path;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java WeightedMajorityTest */
public final class WeightedMajorityTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    public static void main(String[] args) throws Exception {
        boolean threw = false;
        try { WeightedMajority.run(new String[] { "U" }, "U", 0.6); } catch (IllegalArgumentException e) { threw = true; }
        check(threw, "gamma > 1/2 rejected");
        WeightedMajority.Result r = WeightedMajority.run(new String[] { "", "" }, "", 0.5);
        check(r.predictions.isEmpty() && r.mistakes == 0 && r.weights[0] == 1.0, "empty sequence");
        r = WeightedMajority.run(new String[] { "UDDU" }, "UUDD", 0.3);
        check(r.predictions.equals("UDDU") && r.mistakes == 2, "single expert copied");

        Random rng = new Random(12);
        double[] gammas = { 0.05, 0.1, 0.25, 0.4, 0.5 };
        for (int rep = 0; rep < 400; rep++) {
            int n = 1 + rng.nextInt(8), T = rng.nextInt(121);
            double g = gammas[rng.nextInt(gammas.length)];
            StringBuilder out = new StringBuilder();
            for (int t = 0; t < T; t++) out.append(rng.nextBoolean() ? 'U' : 'D');
            String[] calls = new String[n];
            for (int i = 0; i < n; i++) {
                double acc = rng.nextDouble();
                StringBuilder sb = new StringBuilder();
                for (int t = 0; t < T; t++) {
                    char o = out.charAt(t);
                    sb.append(rng.nextDouble() < acc ? o : (o == 'U' ? 'D' : 'U'));
                }
                calls[i] = sb.toString();
            }
            r = WeightedMajority.run(calls, out.toString(), g);
            int best = Integer.MAX_VALUE;
            boolean wOk = true;
            for (int i = 0; i < n; i++) {
                best = Math.min(best, r.expertMistakes[i]);
                wOk &= Math.abs(r.weights[i] - Math.pow(1 - g, r.expertMistakes[i])) < 1e-12;
            }
            check(wOk, "weights = (1 - gamma)^mistakes " + rep);
            check(r.mistakes <= WeightedMajority.mistakeBound(best, n, g) + 1e-9, "mistake bound " + rep);
        }

        WeightedMajority.Data d = WeightedMajority.load(Path.of("../data/klci_calls.csv"));
        r = WeightedMajority.run(d.calls(), d.outcomes(), WeightedMajority.GAMMA);
        check(r.predictions.equals("UUUUDDUUDUUDUDU"), "predictions");
        check(r.mistakes == 4, "4 mistakes");
        check(r.expertMistakes[0] == 1 && r.expertMistakes[1] == 6 && r.expertMistakes[2] == 7 && r.expertMistakes[3] == 8, "expert mistakes");
        check(String.format("%.6f", r.weights[1]).equals("0.177979"), "BANK_A weight");
        check(String.format("%.2f", WeightedMajority.mistakeBound(1, 4, 0.25)).equals("13.59"), "bound");
        check(r.predictions.substring(8).equals(d.outcomes().substring(8)), "no mistakes after day 8");
        System.out.println("All " + passed + " checks passed.");
    }
}
