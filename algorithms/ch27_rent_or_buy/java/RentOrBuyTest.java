import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java RentOrBuyTest */
public final class RentOrBuyTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    public static void main(String[] args) throws Exception {
        check(RentOrBuy.runBreakEven(0, 400, 4000) == 0, "no project");
        check(RentOrBuy.runBreakEven(5, 500, 300) == 300, "buy at once when cheaper than a day");
        for (long[] rb : new long[][] { { 400, 4000 }, { 300, 1000 }, { 7, 50 }, { 10, 10 } }) {
            long r = rb[0], b = rb[1], t = RentOrBuy.breakEvenDay(r, b);
            for (long d = 1; d < 4 * t + 3; d++)
                check(RentOrBuy.runBreakEven(d, r, b) == RentOrBuy.thresholdCost(d, t, r, b), "day-by-day " + r + "/" + b + " d=" + d);
            for (long u = 1; u < 25; u++)
                check(RentOrBuy.worstRatio(u, r, b).equals(RentOrBuy.worstRatioBrute(u, r, b, 60)), "worst at d=t");
        }
        Random rng = new Random(27);
        for (int k = 0; k < 60; k++) {
            long r = 1 + rng.nextInt(20), b = r * (1 + rng.nextInt(30)), t = RentOrBuy.breakEvenDay(r, b);
            RentOrBuy.Ratio lower = RentOrBuy.Ratio.of(2 * b - r, b);                   // 2 - r/B
            check(RentOrBuy.worstRatio(t, r, b).equals(lower), "break-even ratio 2 - r/B");
            boolean all = true;
            for (long u = 1; u < 3 * t + 2; u++) all &= RentOrBuy.worstRatio(u, r, b).compareTo(lower) >= 0;
            check(all, "deterministic lower bound");
        }
        for (int k = 0; k < 500; k++) {
            long r = 1 + rng.nextInt(50), b = 1 + rng.nextInt(2000), d = 1 + rng.nextInt(300);
            long c = RentOrBuy.runBreakEven(d, r, b), o = RentOrBuy.optCost(d, r, b);
            check(c < 2 * o && c >= o, "ratio below 2, random demand");
        }
        String json = Files.readString(Path.of("../data/gpu_projects.json"));
        List<RentOrBuy.Project> ps = RentOrBuy.projects(json);
        check(ps.size() == 5 && ps.get(2).days() == 10, "load projects");
        long sum = 0;
        for (RentOrBuy.Project p : ps) sum += RentOrBuy.runBreakEven(p.days(), 400, 4000);
        check(sum == 27600, "break-even total");
        check(RentOrBuy.worstRatio(10, 400, 4000).toString().equals("19/10"), "ratio 19/10");
        System.out.println("All " + passed + " checks passed.");
    }
}
