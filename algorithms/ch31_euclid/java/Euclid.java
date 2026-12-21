import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

/**
 * Euclid's algorithm (CLRS 4th ed., Section 31.2): find the common cycle on which
 * several recurring payment streams fall on the same day, via lcm(a, b) = a / gcd(a, b) * b.
 *
 * Run: javac Euclid.java && java Euclid ../data/payment_cycles.csv
 */
public final class Euclid {
    public record Stream(String name, long days) { }

    public static final class Stats { public long calls, mods; }

    private Euclid() { }

    /** CLRS EUCLID(a, b) for a, b >= 0. */
    public static long euclid(long a, long b, Stats s) {
        if (s != null) s.calls++;
        if (b == 0) return a;                      // CLRS: if b == 0 return a
        if (s != null) s.mods++;
        return euclid(b, a % b, s);                // CLRS: return EUCLID(b, a mod b)
    }

    public static long gcd(long a, long b) { return euclid(a, b, null); }

    /** lcm via gcd; divides first so the intermediate value stays small. */
    public static long lcm(long a, long b, Stats s) {
        if (a == 0 || b == 0) return 0;
        return Math.multiplyExact(a / euclid(a, b, s), b);
    }

    static List<Stream> load(Path csv) throws IOException {
        List<Stream> out = new ArrayList<>();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",");
            out.add(new Stream(f[0], Long.parseLong(f[1].trim())));
        }
        return out;
    }

    public static void main(String[] args) throws IOException {
        List<Stream> streams = load(Path.of(args.length > 0 ? args[0] : "../data/payment_cycles.csv"));
        Stats s = new Stats();
        long L = streams.get(0).days();
        for (Stream st : streams.subList(1, streams.size())) {
            long g = euclid(L, st.days(), s);
            long next = L / g * st.days();
            System.out.println("gcd(" + L + ", " + st.days() + ") = " + g + "  ->  lcm = " + next);
            L = next;
        }
        System.out.println("All " + streams.size() + " payment streams fall on the same day every " + L + " days");
        System.out.println("EUCLID calls: " + s.calls + "  mod operations: " + s.mods);
    }
}
