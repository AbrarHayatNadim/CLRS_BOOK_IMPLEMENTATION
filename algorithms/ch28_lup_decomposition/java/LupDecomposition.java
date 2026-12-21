import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * LU / LUP decomposition and LUP-SOLVE (CLRS 4th ed., Section 28.1): replicating a structured note.
 * Row s of A is what one unit of each traded asset pays in market scenario s; b is the note's payoff.
 * The holdings x with A x = b replicate the note, and their cost is the note's no-arbitrage price.
 *
 * Run: javac LupDecomposition.java && java LupDecomposition ../data/note_payoffs.csv
 */
public final class LupDecomposition {
    private LupDecomposition() { }

    public static final class SingularMatrixException extends RuntimeException {
        SingularMatrixException(String m) { super(m); }
    }

    /** CLRS LU-DECOMPOSITION (no pivoting). Returns {L, U}; throws on a zero pivot. */
    public static double[][][] luDecomposition(double[][] A0) {
        int n = A0.length;
        double[][] a = copy(A0), L = new double[n][n], U = new double[n][n];
        for (int i = 0; i < n; i++) L[i][i] = 1.0;
        for (int k = 0; k < n; k++) {
            if (a[k][k] == 0) throw new SingularMatrixException("zero pivot: use LUP-DECOMPOSITION");
            U[k][k] = a[k][k];
            for (int i = k + 1; i < n; i++) {
                L[i][k] = a[i][k] / a[k][k];
                U[k][i] = a[k][i];
            }
            for (int i = k + 1; i < n; i++)
                for (int j = k + 1; j < n; j++) a[i][j] = a[i][j] - L[i][k] * U[k][j];
        }
        return new double[][][] { L, U };
    }

    /** CLRS LUP-DECOMPOSITION, in place: A becomes L (strictly below diagonal) and U. Returns pi. */
    public static int[] lupDecomposition(double[][] A) {
        int n = A.length;
        int[] pi = new int[n];
        for (int i = 0; i < n; i++) pi[i] = i;
        for (int k = 0; k < n; k++) {
            double p = 0; int kk = k;
            for (int i = k; i < n; i++)
                if (Math.abs(A[i][k]) > p) { p = Math.abs(A[i][k]); kk = i; }
            if (p == 0) throw new SingularMatrixException("singular matrix");
            int t = pi[k]; pi[k] = pi[kk]; pi[kk] = t;            // exchange pi[k] with pi[k']
            double[] r = A[k]; A[k] = A[kk]; A[kk] = r;            // exchange rows k and k'
            for (int i = k + 1; i < n; i++) {
                A[i][k] = A[i][k] / A[k][k];                        // multiplier l_ik
                for (int j = k + 1; j < n; j++) A[i][j] = A[i][j] - A[i][k] * A[k][j];
            }
        }
        return pi;
    }

    /** Split an in-place LUP result into {L, U}. */
    public static double[][][] splitLu(double[][] A) {
        int n = A.length;
        double[][] L = new double[n][n], U = new double[n][n];
        for (int i = 0; i < n; i++)
            for (int j = 0; j < n; j++) {
                if (i == j) L[i][j] = 1.0; else if (j < i) L[i][j] = A[i][j];
                if (j >= i) U[i][j] = A[i][j];
            }
        return new double[][][] { L, U };
    }

    /** CLRS LUP-SOLVE: forward substitution L y = P b, then back substitution U x = y. */
    public static double[] lupSolve(double[][] L, double[][] U, int[] pi, double[] b) {
        int n = L.length;
        double[] y = new double[n], x = new double[n];
        for (int i = 0; i < n; i++) {
            double s = b[pi[i]];
            for (int j = 0; j < i; j++) s -= L[i][j] * y[j];
            y[i] = s;
        }
        for (int i = n - 1; i >= 0; i--) {
            double s = y[i];
            for (int j = i + 1; j < n; j++) s -= U[i][j] * x[j];
            x[i] = s / U[i][i];
        }
        return x;
    }

    public static double[] solve(double[][] A, double[] b) {
        double[][] a = copy(A);
        int[] pi = lupDecomposition(a);
        double[][][] lu = splitLu(a);
        return lupSolve(lu[0], lu[1], pi, b);
    }

    static double[][] copy(double[][] A) {
        double[][] c = new double[A.length][];
        for (int i = 0; i < A.length; i++) c[i] = A[i].clone();
        return c;
    }

    /** Parsed data file: scenarios, assets, payoff matrix, note payoffs and asset prices. */
    public record Data(List<String> scenarios, List<String> assets, double[][] A, Map<String, double[]> notes,
                       double[] prices) { }

    static Data load(Path csv) throws IOException {
        List<String[]> rows = new ArrayList<>();
        for (String l : Files.readAllLines(csv)) if (!l.isBlank()) rows.add(l.split(",", -1));
        String[] head = rows.get(0);
        List<String> assets = new ArrayList<>(), scen = new ArrayList<>();
        for (int c = 1; c < head.length; c++) if (!head[c].startsWith("NOTE")) assets.add(head[c]);
        int na = assets.size();
        List<double[]> A = new ArrayList<>();
        Map<String, double[]> notes = new LinkedHashMap<>();
        double[] prices = new double[na];
        List<String[]> body = new ArrayList<>();
        for (String[] r : rows.subList(1, rows.size())) {
            if (r[0].equals("price")) { for (int c = 0; c < na; c++) prices[c] = Double.parseDouble(r[1 + c]); }
            else body.add(r);
        }
        for (int c = 1 + na; c < head.length; c++) notes.put(head[c], new double[body.size()]);
        for (int k = 0; k < body.size(); k++) {
            String[] r = body.get(k);
            scen.add(r[0]);
            double[] row = new double[na];
            for (int c = 0; c < na; c++) row[c] = Double.parseDouble(r[1 + c]);
            A.add(row);
            for (int c = 1 + na; c < head.length; c++) notes.get(head[c])[k] = Double.parseDouble(r[c]);
        }
        return new Data(scen, assets, A.toArray(new double[0][]), notes, prices);
    }

    static String fmt(double v, int d) {
        String s = String.format("%." + d + "f", v);
        return s.equals("-0." + "0".repeat(d)) ? "0." + "0".repeat(d) : s;
    }

    public static void main(String[] args) throws IOException {
        Data d = load(Path.of(args.length > 0 ? args[0] : "../data/note_payoffs.csv"));
        double[][] a = copy(d.A());
        int[] pi = lupDecomposition(a);                       // factor once ...
        double[][][] lu = splitLu(a);
        StringBuilder sb = new StringBuilder("pi:");
        List<String> piv = new ArrayList<>();
        for (int p : pi) { sb.append(' ').append(p); piv.add(d.scenarios().get(p)); }
        System.out.println(sb + "   pivot rows: " + String.join(", ", piv));
        sb = new StringBuilder("U diagonal:");
        for (int i = 0; i < pi.length; i++) sb.append(' ').append(fmt(lu[1][i][i], 4));
        System.out.println(sb);
        for (Map.Entry<String, double[]> e : d.notes().entrySet()) {   // ... then solve each note in Theta(n^2)
            double[] x = lupSolve(lu[0], lu[1], pi, e.getValue());
            double price = 0;
            List<String> parts = new ArrayList<>();
            for (int i = 0; i < x.length; i++) { parts.add(d.assets().get(i) + " " + fmt(x[i], 4)); price += d.prices()[i] * x[i]; }
            System.out.println(e.getKey() + ": " + String.join(", ", parts) + "  price RM " + fmt(price, 4));
        }
    }
}
