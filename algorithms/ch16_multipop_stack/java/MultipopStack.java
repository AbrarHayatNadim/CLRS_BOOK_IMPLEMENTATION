import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

/**
 * Multipop stack with amortized analysis (CLRS 4th ed., Sections 16.1-16.3): a broker's
 * order-entry desk pushes new orders, "undo" pops the latest, "cancel last k" is MULTIPOP(S, k).
 * Accounting charges: PUSH 2, POP 0, MULTIPOP 0; potential Phi = number of items on the stack.
 *
 * Run: javac MultipopStack.java && java MultipopStack ../data/session_orders.csv
 */
public final class MultipopStack {
    /** One operation: actual cost, amortized cost (actual + change in potential), size after. */
    public record Record(String op, int actual, int amortized, int size, List<String> popped) { }

    private final ArrayList<String> s = new ArrayList<>();
    public final List<Record> history = new ArrayList<>();

    public boolean stackEmpty() { return s.isEmpty(); }          // CLRS: STACK-EMPTY(S)
    public List<String> items() { return List.copyOf(s); }

    private void log(String op, int actual, List<String> popped) {
        int before = s.size() - (op.equals("push") ? 1 : 0) + popped.size();
        history.add(new Record(op, actual, actual + s.size() - before, s.size(), popped));
    }

    private String popOne() {
        if (stackEmpty()) throw new IllegalStateException("underflow");
        return s.remove(s.size() - 1);
    }

    public void push(String x) { s.add(x); log("push", 1, List.of()); }   // CLRS: PUSH(S, x)

    public String pop() {                                                    // CLRS: POP(S)
        String x = popOne();
        log("pop", 1, List.of(x));
        return x;
    }

    public List<String> multipop(int k) {                                    // CLRS: MULTIPOP(S, k)
        List<String> popped = new ArrayList<>();
        while (!stackEmpty() && k > 0) {
            popped.add(popOne());
            k--;
        }
        log("multipop", popped.size(), popped);
        return popped;
    }

    public int totalActual() { return history.stream().mapToInt(Record::actual).sum(); }
    public int totalAmortized() { return history.stream().mapToInt(Record::amortized).sum(); }

    /** Each row: {op, order, k}. */
    static List<String[]> load(Path csv) throws IOException {
        List<String[]> out = new ArrayList<>();
        List<String> lines = Files.readAllLines(csv);
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] f = line.split(",", -1);
            out.add(new String[] { f[0], f[1], f[3] });
        }
        return out;
    }

    static MultipopStack run(List<String[]> ops) {
        MultipopStack st = new MultipopStack();
        for (String[] o : ops) {
            switch (o[0]) {
                case "push" -> st.push(o[1]);
                case "pop" -> st.pop();
                case "multipop" -> st.multipop(Integer.parseInt(o[2]));
                default -> throw new IllegalArgumentException(o[0]);
            }
        }
        return st;
    }

    public static void main(String[] args) throws IOException {
        MultipopStack st = run(load(Path.of(args.length > 0 ? args[0] : "../data/session_orders.csv")));
        int n = st.history.size();
        int max = st.history.stream().mapToInt(Record::actual).max().orElse(0);
        System.out.println("Operations: " + n + "  Actual cost: " + st.totalActual() + "  Amortized cost: "
                + st.totalAmortized() + "  Bound 2n: " + 2 * n);
        System.out.println("Most expensive operation: " + max + "  Still open: "
                + (st.stackEmpty() ? "none" : String.join(", ", st.items())));
    }
}
