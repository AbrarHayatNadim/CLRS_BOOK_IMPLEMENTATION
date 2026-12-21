import java.io.IOException;
import java.math.BigDecimal;
import java.math.RoundingMode;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * Rent-or-buy (CLRS 4th ed., Section 27.1; the elevator-or-stairs problem): rent a cloud GPU server at r per day
 * or buy it for B, without knowing how long the project lasts. BREAK-EVEN buys on the first day t with t*r >= B;
 * it is (2 - r/B)-competitive when r divides B, the best any deterministic strategy can do.
 *
 * Run: javac RentOrBuy.java && java RentOrBuy ../data/gpu_projects.json
 */
public final class RentOrBuy {
    /** Exact non-negative fraction num/den in lowest terms. */
    public record Ratio(long num, long den) implements Comparable<Ratio> {
        public static Ratio of(long n, long d) { long g = gcd(n, d); return new Ratio(n / g, d / g); }
        public int compareTo(Ratio o) { return Long.compare(num * o.den, o.num * den); }
        public double value() { return (double) num / den; }
        @Override public String toString() { return den == 1 ? Long.toString(num) : num + "/" + den; }
    }

    public record Project(String name, int days) { }

    private RentOrBuy() { }

    static long gcd(long a, long b) { while (b != 0) { long t = a % b; a = b; b = t; } return Math.max(a, 1); }

    public static long optCost(long d, long r, long b) { return Math.min(d * r, b); }

    public static long thresholdCost(long d, long t, long r, long b) { return d < t ? d * r : (t - 1) * r + b; }

    public static long breakEvenDay(long r, long b) { return (b + r - 1) / r; }

    /** Day-by-day online run: the strategy only ever learns that the project needs one more day. */
    public static long runBreakEven(long d, long r, long b) {
        long t = breakEvenDay(r, b), paid = 0;
        boolean owned = false;
        for (long day = 1; day <= d; day++) {
            if (owned) continue;
            if (day < t) paid += r;
            else { paid += b; owned = true; }
        }
        return paid;
    }

    public static Ratio worstRatio(long t, long r, long b) { return Ratio.of(thresholdCost(t, t, r, b), optCost(t, r, b)); }

    public static Ratio worstRatioBrute(long t, long r, long b, long horizon) {
        Ratio best = Ratio.of(0, 1);
        for (long d = 1; d <= horizon; d++) {
            Ratio x = Ratio.of(thresholdCost(d, t, r, b), optCost(d, r, b));
            if (x.compareTo(best) > 0) best = x;
        }
        return best;
    }

    /** {best day, its ratio} over t = 1..tMax (ties to the earlier day). */
    public static Object[] bestThreshold(long r, long b, long tMax) {
        long bt = 1;
        Ratio bw = worstRatio(1, r, b);
        for (long t = 2; t <= tMax; t++) if (worstRatio(t, r, b).compareTo(bw) < 0) { bt = t; bw = worstRatio(t, r, b); }
        return new Object[] { bt, bw };
    }

    static String fmt(double x, int d) { return new BigDecimal(x).setScale(d, RoundingMode.HALF_EVEN).toPlainString(); }

    static long intField(String json, String key) {
        Matcher m = Pattern.compile("\"" + key + "\"\\s*:\\s*(\\d+)").matcher(json);
        if (!m.find()) throw new IllegalArgumentException("missing " + key);
        return Long.parseLong(m.group(1));
    }

    static List<Project> projects(String json) {
        List<Project> out = new ArrayList<>();
        Matcher m = Pattern.compile("\"name\"\\s*:\\s*\"([^\"]*)\"\\s*,\\s*\"days\"\\s*:\\s*(\\d+)").matcher(json);
        while (m.find()) out.add(new Project(m.group(1), Integer.parseInt(m.group(2))));
        return out;
    }

    public static void main(String[] args) throws IOException {
        String json = Files.readString(Path.of(args.length > 0 ? args[0] : "../data/gpu_projects.json"));
        long r = intField(json, "rent_per_day"), b = intField(json, "buy_price");
        long t = breakEvenDay(r, b);
        Ratio wr = worstRatio(t, r, b);
        System.out.println("Rent RM " + r + "/day, buy RM " + b + ": BREAK-EVEN buys on day " + t + "; competitive ratio "
                + wr + " = " + fmt(wr.value(), 3));
        Object[] best = bestThreshold(r, b, 4 * t);
        System.out.println("Best deterministic day to buy: " + best[0] + " (ratio " + fmt(((Ratio) best[1]).value(), 3)
                + "); always renting has no bounded ratio");
        long[] tot = new long[4];
        Ratio[] worst = { Ratio.of(0, 1), Ratio.of(0, 1), Ratio.of(0, 1) };
        for (Project p : projects(json)) {
            long d = p.days();
            long[] c = { d * r, b, runBreakEven(d, r, b), optCost(d, r, b) };
            for (int i = 0; i < 4; i++) tot[i] += c[i];
            for (int i = 0; i < 3; i++) { Ratio x = Ratio.of(c[i], c[3]); if (x.compareTo(worst[i]) > 0) worst[i] = x; }
            System.out.println(p.name() + " (" + d + " days): always rent " + c[0] + ", buy now " + c[1] + ", break-even "
                    + c[2] + ", offline OPT " + c[3] + ", ratio " + fmt((double) c[2] / c[3], 3));
        }
        System.out.println("Total: always rent " + tot[0] + ", buy now " + tot[1] + ", break-even " + tot[2] + ", offline OPT " + tot[3]);
        System.out.println("Worst ratio on these projects: always rent " + fmt(worst[0].value(), 3) + ", buy now "
                + fmt(worst[1].value(), 3) + ", break-even " + fmt(worst[2].value(), 3));
    }
}
