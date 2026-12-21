import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

/**
 * Stack (CLRS 4th ed., Section 10.1.3): an array S[1..n] with index top; STACK-EMPTY,
 * PUSH and POP in O(1). Used to check the brackets in spreadsheet formulas.
 *
 * Run: javac BracketStack.java && java BracketStack ../data/formulas.txt
 */
public final class BracketStack {
    public static final class StackUnderflow extends RuntimeException { StackUnderflow() { super("underflow"); } }
    public static final class StackOverflow extends RuntimeException { StackOverflow() { super("overflow"); } }

    /** Fixed-capacity array stack, as in CLRS Figure 10.1. */
    public static final class Stack<T> {
        private final Object[] s;
        private int top = 0;                                  // CLRS S.top (number of items)

        public Stack(int capacity) {
            if (capacity < 1) throw new IllegalArgumentException("capacity must be positive");
            s = new Object[capacity];
        }
        public boolean stackEmpty() { return top == 0; }      // CLRS STACK-EMPTY
        public void push(T x) {                               // CLRS PUSH
            if (top == s.length) throw new StackOverflow();
            s[top++] = x;
        }
        @SuppressWarnings("unchecked")
        public T pop() {                                      // CLRS POP
            if (stackEmpty()) throw new StackUnderflow();
            T x = (T) s[--top];
            s[top] = null;
            return x;
        }
        @SuppressWarnings("unchecked")
        public T peek() { if (stackEmpty()) throw new StackUnderflow(); return (T) s[top - 1]; }
        public int size() { return top; }
    }

    public record Verdict(boolean ok, String message, int position, int maxDepth) { }

    private record Open(char ch, int pos) { }

    private BracketStack() { }

    private static char opener(char close) { return close == ')' ? '(' : close == ']' ? '[' : '{'; }

    public static Verdict checkBrackets(String f, int capacity) {
        Stack<Open> st = new Stack<>(capacity);
        int depth = 0;
        for (int pos = 0; pos < f.length(); pos++) {
            char ch = f.charAt(pos);
            if (ch == '(' || ch == '[' || ch == '{') {
                try { st.push(new Open(ch, pos)); }
                catch (StackOverflow e) { return new Verdict(false, "nested deeper than " + capacity + " at column " + (pos + 1), pos + 1, depth); }
                depth = Math.max(depth, st.size());
            } else if (ch == ')' || ch == ']' || ch == '}') {
                Open o;
                try { o = st.pop(); }
                catch (StackUnderflow e) { return new Verdict(false, "'" + ch + "' at column " + (pos + 1) + " has no opening bracket", pos + 1, depth); }
                if (o.ch() != opener(ch))
                    return new Verdict(false, "'" + ch + "' at column " + (pos + 1) + " closes '" + o.ch() + "' from column " + (o.pos() + 1), pos + 1, depth);
            }
        }
        if (!st.stackEmpty()) {
            Open o = st.peek();
            return new Verdict(false, "'" + o.ch() + "' at column " + (o.pos() + 1) + " is never closed", o.pos() + 1, depth);
        }
        return new Verdict(true, "balanced", 0, depth);
    }

    static List<String> load(Path p) throws IOException {
        List<String> out = new ArrayList<>();
        for (String line : Files.readAllLines(p)) if (!line.isBlank()) out.add(line.strip());
        return out;
    }

    public static void main(String[] args) throws IOException {
        List<String> formulas = load(Path.of(args.length > 0 ? args[0] : "../data/formulas.txt"));
        int good = 0;
        for (int k = 0; k < formulas.size(); k++) {
            Verdict v = checkBrackets(formulas.get(k), 8);
            if (v.ok()) good++;
            System.out.printf("%d. %-30s %s: %s (max depth %d)%n", k + 1, formulas.get(k), v.ok() ? "OK" : "ERROR", v.message(), v.maxDepth());
        }
        System.out.println("Balanced: " + good + " of " + formulas.size());
    }
}
