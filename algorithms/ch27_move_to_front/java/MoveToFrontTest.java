import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java MoveToFrontTest */
public final class MoveToFrontTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    static long brute(List<String> l0, List<String> req) {
        if (req.isEmpty()) return 0;
        long best = Long.MAX_VALUE;
        for (List<String> m : MoveToFront.permutations(l0)) best = Math.min(best, MoveToFront.inversions(l0, m) + go(0, m, req));
        return best;
    }

    static long go(int t, List<String> l, List<String> req) {
        if (t == req.size()) return 0;
        long acc = l.indexOf(req.get(t)) + 1, best = Long.MAX_VALUE;
        for (List<String> m : MoveToFront.permutations(l)) best = Math.min(best, MoveToFront.inversions(l, m) + go(t + 1, m, req));
        return acc + best;
    }

    public static void main(String[] args) throws Exception {
        check(MoveToFront.moveToFront(List.of("a"), List.of(), null)[0] == 0, "empty requests");
        check(MoveToFront.moveToFront(List.of("a"), List.of("a", "a"), null)[0] == 2, "single item");
        check(MoveToFront.inversions(List.of("a", "b", "c"), List.of("c", "b", "a")) == 3, "inversions");
        Random rng = new Random(9);
        List<String> xyz = List.of("x", "y", "z");
        for (int k = 0; k < 25; k++) {
            List<String> req = new ArrayList<>();
            int m = rng.nextInt(5);
            for (int i = 0; i < m; i++) req.add(xyz.get(rng.nextInt(3)));
            check(MoveToFront.offlineOpt(xyz, req) == brute(xyz, req), "DP = brute force " + req);
        }
        List<String> abcd = List.of("a", "b", "c", "d");
        for (int k = 0; k < 80; k++) {
            List<String> req = new ArrayList<>();
            int m = 1 + rng.nextInt(10);
            for (int i = 0; i < m; i++) { int r = rng.nextInt(6); req.add(r >= 4 ? "a" : abcd.get(r)); }
            long[] c = MoveToFront.moveToFront(abcd, req, null);
            long opt = MoveToFront.offlineOpt(abcd, req);
            long bs = (Long) MoveToFront.bestStatic(abcd, req)[0];
            check(c[0] + c[1] <= 4 * opt, "4-competitive " + req);
            check(opt <= bs && bs <= MoveToFront.staticCost(abcd, req), "OPT <= best static <= static");
        }
        String json = Files.readString(Path.of("../data/payees.json"));
        List<String> l0 = MoveToFront.strings(json, "initial_list"), req = MoveToFront.strings(json, "requests");
        long[] c = MoveToFront.moveToFront(l0, req, null);
        check(c[0] == 24 && c[1] == 12, "payee MTF cost");
        check(MoveToFront.staticCost(l0, req) == 51, "payee static");
        check((Long) MoveToFront.bestStatic(l0, req)[0] == 27, "payee best static");
        check(MoveToFront.offlineOpt(l0, req) == 24, "payee OPT");
        System.out.println("All " + passed + " checks passed.");
    }
}
