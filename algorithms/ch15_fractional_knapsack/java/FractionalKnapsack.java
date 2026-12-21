import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/**
 * Fractional knapsack (CLRS 4th ed., Section 15.2): load a coastal barge with
 * divisible bulk commodities to maximise cargo value. Greedy by value per tonne:
 * densities are compared exactly (cross-multiplication), ties keep input order.
 *
 * Run: javac FractionalKnapsack.java && java FractionalKnapsack ../data/barge_cargo.csv
 */
public final class FractionalKnapsack {
    public record Item(String name, int weight, int value) { }

    /** amounts[i] = tonnes taken of item i; total = cargo value. */
    public record Plan(double total, double[] amounts) { }

    public static final int CAPACITY = 50;

    private FractionalKnapsack() { }

    /** Indices by value/weight, largest first; List.sort is stable so ties keep input order. */
    public static List<Integer> byDensity(List<Item> items) {
        List<Integer> idx = new ArrayList<>();
        for (int i = 0; i < items.size(); i++) idx.add(i);
        idx.sort((a, b) -> Long.compare((long) items.get(b).value() * items.get(a).weight(),
                                        (long) items.get(a).value() * items.get(b).weight()));
        return idx;
    }

    /** CLRS 15.2 greedy: take as much as possible of the densest remaining item. */
    public static Plan solve(List<Item> items, double capacity) {
        double room = capacity, total = 0;
        double[] take = new double[items.size()];
        for (int i : byDensity(items)) {
            if (room <= 0) break;
            Item it = items.get(i);
            double amount = Math.min(it.weight(), room);      // as much as fits
            take[i] = amount;
            total += it.value() * amount / it.weight();         // proportional value
            room -= amount;
        }
        return new Plan(total, take);
    }

    static List<Item> load(Path csv) throws IOException {
        List<Item> out = new ArrayList<>();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] p = line.split(",");
            out.add(new Item(p[0], Integer.parseInt(p[1]), Integer.parseInt(p[2])));
        }
        return out;
    }

    public static void main(String[] args) throws IOException {
        List<Item> items = load(Path.of(args.length > 0 ? args[0] : "../data/barge_cargo.csv"));
        Plan p = solve(items, CAPACITY);
        List<String> parts = new ArrayList<>();
        double loaded = 0;
        for (int i : byDensity(items)) {
            if (p.amounts()[i] <= 0) continue;
            loaded += p.amounts()[i];
            parts.add(String.format(Locale.ROOT, "%s %.2f t%s", items.get(i).name(), p.amounts()[i],
                    p.amounts()[i] < items.get(i).weight() ? " (part)" : ""));
        }
        System.out.println("Load plan: " + String.join(", ", parts));
        System.out.println(String.format(Locale.ROOT, "Cargo value: RM %.2fk  Tonnes loaded: %.2f of %d", p.total(), loaded, CAPACITY));
    }
}
