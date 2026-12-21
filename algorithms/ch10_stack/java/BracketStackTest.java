import java.nio.file.Path;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.List;
import java.util.Random;

/** Dependency-free tests. Run: javac *.java && java BracketStackTest */
public final class BracketStackTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    static boolean reference(String s) {
        StringBuilder b = new StringBuilder();
        for (char c : s.toCharArray()) if ("()[]{}".indexOf(c) >= 0) b.append(c);
        String t = b.toString();
        while (true) {
            String u = t.replace("()", "").replace("[]", "").replace("{}", "");
            if (u.equals(t)) return t.isEmpty();
            t = u;
        }
    }

    public static void main(String[] args) throws Exception {
        BracketStack.Stack<Integer> s = new BracketStack.Stack<>(3);
        check(s.stackEmpty(), "new stack empty");
        try { s.pop(); check(false, "underflow"); } catch (BracketStack.StackUnderflow e) { check(true, "underflow"); }
        s.push(1); s.push(2); s.push(3);
        try { s.push(4); check(false, "overflow"); } catch (BracketStack.StackOverflow e) { check(s.size() == 3, "overflow"); }
        check(s.pop() == 3 && s.pop() == 2 && s.pop() == 1 && s.stackEmpty(), "LIFO order");

        Random rng = new Random(4);
        BracketStack.Stack<Integer> st = new BracketStack.Stack<>(10);
        ArrayDeque<Integer> ref = new ArrayDeque<>();
        boolean ok = true;
        for (int k = 0; k < 3000; k++) {
            if (rng.nextDouble() < 0.55) {
                int x = rng.nextInt(100);
                if (ref.size() == 10) {
                    try { st.push(x); ok = false; } catch (BracketStack.StackOverflow e) { /* expected */ }
                } else { st.push(x); ref.push(x); }
            } else if (ref.isEmpty()) {
                try { st.pop(); ok = false; } catch (BracketStack.StackUnderflow e) { /* expected */ }
            } else ok &= st.pop().equals(ref.pop());
            ok &= st.size() == ref.size() && st.stackEmpty() == ref.isEmpty();
        }
        check(ok, "random ops match ArrayDeque");

        check(BracketStack.checkBrackets("", 8).ok() && BracketStack.checkBrackets("=A1+B1", 8).ok(), "no brackets");
        check(!BracketStack.checkBrackets("([)]", 8).ok(), "crossed");
        check(!BracketStack.checkBrackets("((((x))))", 3).ok() && BracketStack.checkBrackets("((((x))))", 4).ok(), "capacity");
        String alpha = "()[]{}x";
        boolean agree = true;
        for (int k = 0; k < 4000; k++) {
            StringBuilder b = new StringBuilder();
            int len = rng.nextInt(13);
            for (int j = 0; j < len; j++) b.append(alpha.charAt(rng.nextInt(alpha.length())));
            agree &= BracketStack.checkBrackets(b.toString(), 20).ok() == reference(b.toString());
        }
        check(agree, "random strings match reference");

        List<String> f = BracketStack.load(Path.of("../data/formulas.txt"));
        List<Boolean> oks = new ArrayList<>();
        for (String x : f) oks.add(BracketStack.checkBrackets(x, 8).ok());
        check(oks.equals(List.of(true, true, true, false, false, false)), "formula verdicts");
        check(BracketStack.checkBrackets(f.get(3), 8).message().equals("'}' at column 16 closes '(' from column 10"), "mismatch message");
        check(BracketStack.checkBrackets(f.get(4), 8).position() == 21 && BracketStack.checkBrackets(f.get(5), 8).position() == 9, "error columns");
        System.out.println("All " + passed + " checks passed.");
    }
}
