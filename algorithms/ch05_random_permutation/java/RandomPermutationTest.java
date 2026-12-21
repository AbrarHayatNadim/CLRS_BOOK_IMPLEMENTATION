import java.nio.file.Path;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Deque;
import java.util.List;

/** Dependency-free tests. Run: javac *.java && java RandomPermutationTest */
public final class RandomPermutationTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    /** Replays fixed choices so every possible run can be enumerated. */
    static final class Scripted implements RandomPermutation.Rand {
        final Deque<Integer> q;
        Scripted(List<Integer> c) { q = new ArrayDeque<>(c); }
        @Override public int randint(int lo, int hi) {
            int c = q.removeFirst();
            if (c < lo || c > hi) throw new IllegalStateException("choice out of range");
            return c;
        }
    }

    static List<Integer> iota(int n) { List<Integer> a = new ArrayList<>(); for (int i = 0; i < n; i++) a.add(i); return a; }

    public static void main(String[] args) throws Exception {
        RandomPermutation.LCG g = new RandomPermutation.LCG(7);
        int[] want = { 8, 1, 3, 3, 5, 9, 4, 4 };
        boolean same = true;
        for (int w : want) same &= g.randint(0, 9) == w;
        check(same, "LCG sequence matches Python");
        check(Long.toUnsignedString(g.state).equals("5940934178883179151"), "LCG state matches Python");

        List<Integer> e = new ArrayList<>();
        RandomPermutation.randomlyPermute(e, new RandomPermutation.LCG(1));
        check(e.isEmpty(), "empty");
        List<Integer> one = iota(1);
        RandomPermutation.randomlyPermute(one, new RandomPermutation.LCG(1));
        check(one.equals(List.of(0)), "one");

        // every choice sequence j_i in [i, n-1] gives a different order: exactly uniform
        for (int n = 1; n <= 6; n++) {
            int fact = 1;
            for (int i = 2; i <= n; i++) fact *= i;
            int[] seen = new int[fact];
            int[] ch = new int[n];
            for (int i = 0; i < n; i++) ch[i] = i;
            while (true) {
                List<Integer> c = new ArrayList<>();
                for (int x : ch) c.add(x);
                List<Integer> a = iota(n);
                RandomPermutation.randomlyPermute(a, new Scripted(c));
                seen[RandomPermutation.rank(a)]++;
                int k = n - 1;
                while (k >= 0 && ch[k] == n - 1) { ch[k] = k; k--; }
                if (k < 0) break;
                ch[k]++;
            }
            boolean all1 = true;
            for (int v : seen) all1 &= v == 1;
            check(all1, "each order exactly once n=" + n);
        }
        int[] naive = new int[6];
        for (int x = 0; x < 27; x++) {
            List<Integer> a = iota(3);
            RandomPermutation.naivePermute(a, new Scripted(List.of(x / 9, (x / 3) % 3, x % 3)));
            naive[RandomPermutation.rank(a)]++;
        }
        Arrays.sort(naive);
        check(Arrays.equals(naive, new int[] { 4, 4, 4, 5, 5, 5 }), "naive is biased");
        check(RandomPermutation.chiSquareX100(new long[] { 10, 10 }, 20) == 0, "chi-square 0");
        check(RandomPermutation.chiSquareX100(new long[] { 15, 5 }, 20) == 500, "chi-square 5.00");

        List<RandomPermutation.Branch> b = RandomPermutation.load(Path.of("../data/branches.csv"));
        RandomPermutation.LCG rng = new RandomPermutation.LCG(RandomPermutation.SEED);
        RandomPermutation.randomlyPermute(b, rng);
        List<String> codes = new ArrayList<>();
        for (RandomPermutation.Branch x : b) codes.add(x.code());
        check(codes.equals(List.of("SBJ", "BSR", "SHA", "CHR", "KLS", "KLG")), "audit order");
        long[] fy = RandomPermutation.countOrders(false, 4, 120000, rng);
        long[] nv = RandomPermutation.countOrders(true, 4, 120000, rng);
        check(Arrays.stream(fy).min().getAsLong() == 4910 && Arrays.stream(fy).max().getAsLong() == 5119, "fisher-yates min/max");
        check(RandomPermutation.chiSquareX100(fy, 120000) == 1592, "fisher-yates chi-square");
        check(Arrays.stream(nv).min().getAsLong() == 3625 && Arrays.stream(nv).max().getAsLong() == 7179, "naive min/max");
        check(RandomPermutation.chiSquareX100(nv, 120000) == 391826, "naive chi-square");
        System.out.println("All " + passed + " checks passed.");
    }
}
