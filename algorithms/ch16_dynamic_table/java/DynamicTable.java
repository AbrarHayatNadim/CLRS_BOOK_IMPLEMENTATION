import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

/**
 * Dynamic tables (CLRS 4th ed., Section 16.4): a bank's buffer of pending instant transfers.
 * TABLE-INSERT doubles a full table; TABLE-DELETE halves it when the load factor drops below 1/4.
 * Cost: 1 per elementary insert/delete plus 1 per item copied. Potential (times 2, to stay integral):
 * 2*Phi = 2*(2*num - size) if alpha >= 1/2, else size - 2*num. Amortized cost <= 3 (insert), <= 2 (delete).
 *
 * Run: javac DynamicTable.java && java DynamicTable ../data/transfers.csv
 */
public final class DynamicTable {
    /** amortized2 is twice the amortized cost (potentials can be halves). */
    public record Record(String op, int actual, int amortized2, int size, int num, boolean resized) { }

    private String[] table = new String[0];
    private int num = 0;
    public final List<Record> history = new ArrayList<>();

    public int size() { return table.length; }
    public int num() { return num; }

    /** Twice the potential function Phi(T). */
    public int potential2() {
        return 2 * num >= table.length ? 2 * (2 * num - table.length) : table.length - 2 * num;
    }

    private int reallocate(int newSize) {
        table = Arrays.copyOf(table, newSize);   // copies the num live items (the rest are null)
        return num;
    }

    /** CLRS TABLE-INSERT(T, x). */
    public Record insert(String x) {
        int phi2 = potential2(), copies = 0;
        boolean resized = false;
        if (table.length == 0) { table = new String[1]; resized = true; }
        else if (num == table.length) { copies = reallocate(2 * table.length); resized = true; }
        table[num++] = x;
        return log("insert", 1 + copies, phi2, resized);
    }

    /** CLRS TABLE-DELETE(T, x): the last item fills the hole, then contract if alpha < 1/4. */
    public Record delete(String x) {
        int phi2 = potential2(), i = -1;
        for (int j = 0; j < num; j++) if (table[j].equals(x)) { i = j; break; }
        if (i < 0) throw new IllegalArgumentException("not in table: " + x);
        table[i] = table[num - 1];
        table[--num] = null;
        int copies = 0;
        boolean resized = false;
        if (4 * num < table.length) { copies = reallocate(table.length / 2); resized = true; }
        return log("delete", 1 + copies, phi2, resized);
    }

    private Record log(String op, int actual, int phi2Before, boolean resized) {
        Record r = new Record(op, actual, 2 * actual + potential2() - phi2Before, table.length, num, resized);
        history.add(r);
        return r;
    }

    public List<String> items() { return Arrays.asList(Arrays.copyOf(table, num)); }
    public int totalActual() { return history.stream().mapToInt(Record::actual).sum(); }

    /** Each row: {op, id}. */
    static List<String[]> load(Path csv) throws IOException {
        List<String[]> out = new ArrayList<>();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",", -1);
            out.add(new String[] { f[0], f[1] });
        }
        return out;
    }

    static DynamicTable run(List<String[]> ops) {
        DynamicTable t = new DynamicTable();
        for (String[] o : ops) {
            if (o[0].equals("insert")) t.insert(o[1]); else t.delete(o[1]);
        }
        return t;
    }

    public static void main(String[] args) throws IOException {
        List<String[]> ops = load(Path.of(args.length > 0 ? args[0] : "../data/transfers.csv"));
        DynamicTable t = run(ops);
        long ins = ops.stream().filter(o -> o[0].equals("insert")).count(), dels = ops.size() - ins;
        long exp = t.history.stream().filter(r -> r.resized() && r.op().equals("insert") && r.size() > 1).count();
        long con = t.history.stream().filter(r -> r.resized() && r.op().equals("delete")).count();
        int peak = t.history.stream().mapToInt(Record::size).max().orElse(0);
        System.out.println("Operations: " + ops.size() + " (" + ins + " inserts, " + dels + " deletes)  Actual cost: "
                + t.totalActual() + "  Bound 3*inserts + 2*deletes: " + (3 * ins + 2 * dels));
        System.out.println("Expansions: " + exp + "  Contractions: " + con + "  Peak size: " + peak + "  Final size: "
                + t.size() + " holding " + t.num() + " (" + String.join(", ", t.items()) + ")");
    }
}
