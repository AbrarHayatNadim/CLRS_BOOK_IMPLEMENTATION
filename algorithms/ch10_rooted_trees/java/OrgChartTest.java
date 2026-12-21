import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.HashMap;
import java.util.Random;
import java.util.Set;

/** Dependency-free tests. Run: javac *.java && java OrgChartTest */
public final class OrgChartTest {
    private static int passed = 0;
    private static void check(boolean ok, String name) { if (!ok) throw new AssertionError("FAILED: " + name); passed++; }

    static boolean invariants(OrgChart.LCRSTree t) {
        Set<String> seen = new HashSet<>();
        for (String k : t.preorder()) {
            if (!seen.add(k)) return false;
            OrgChart.TreeNode x = t.nodes.get(k);
            for (OrgChart.TreeNode c : t.children(x)) if (c.p != x) return false;
        }
        return seen.equals(t.nodes.keySet()) && t.root.p == null && t.root.rightSibling == null;
    }

    static List<String> refPre(Map<String, List<String>> ref, String v) {
        List<String> out = new ArrayList<>();
        out.add(v);
        for (String c : ref.get(v)) out.addAll(refPre(ref, c));
        return out;
    }

    static boolean throwsIAE(Runnable r) {
        try { r.run(); return false; } catch (IllegalArgumentException e) { return true; }
    }

    public static void main(String[] args) throws Exception {
        OrgChart.LCRSTree one = new OrgChart.LCRSTree();
        one.makeRoot(new OrgChart.TreeNode("CEO", ""));
        check(one.preorder().equals(List.of("CEO")) && one.headcount("CEO") == 0 && one.depth() == 1, "single node");
        check(throwsIAE(() -> one.detach(one.root)), "detach root");
        check(throwsIAE(() -> one.makeRoot(new OrgChart.TreeNode("X", ""))), "second root");

        Random rng = new Random(10);
        for (int n : new int[] { 2, 5, 30, 400 }) {
            OrgChart.LCRSTree t = new OrgChart.LCRSTree();
            Map<String, List<String>> ref = new HashMap<>();
            t.makeRoot(new OrgChart.TreeNode("0", "")); ref.put("0", new ArrayList<>());
            for (int k = 1; k < n; k++) {
                String par = String.valueOf(rng.nextInt(k)), key = String.valueOf(k);
                t.addChild(t.nodes.get(par), new OrgChart.TreeNode(key, ""));
                ref.get(par).add(0, key); ref.put(key, new ArrayList<>());
            }
            boolean ok = t.preorder().equals(refPre(ref, "0")) && invariants(t);
            for (int k = 0; k < n; k++) ok &= t.headcount(String.valueOf(k)) == refPre(ref, String.valueOf(k)).size() - 1;
            check(ok, "random tree n=" + n);
        }

        OrgChart.LCRSTree deep = new OrgChart.LCRSTree();
        deep.makeRoot(new OrgChart.TreeNode("0", ""));
        for (int k = 1; k < 5000; k++) deep.addChild(deep.nodes.get(String.valueOf(k - 1)), new OrgChart.TreeNode(String.valueOf(k), ""));
        check(deep.depth() == 5000 && deep.headcount("0") == 4999, "deep chain without recursion");

        OrgChart.LCRSTree t = OrgChart.load(Path.of("../data/org_chart.csv"));
        check(t.preorder().equals(List.of("CEO", "CFO", "FC", "AP", "TRS", "CTO", "ENG", "BE", "FE", "DATA", "COO", "OPS")), "preorder");
        check(t.headcount("CFO") == 3 && t.headcount("CTO") == 4 && t.headcount("COO") == 1, "headcounts");
        check(t.chainToRoot("FE").equals(List.of("FE", "ENG", "CTO", "CEO")) && t.depth() == 4, "chain and depth");
        check(throwsIAE(() -> t.move("CTO", "BE")), "move under own report");
        t.move("TRS", "COO");
        check(t.headcount("CFO") == 2 && t.headcount("COO") == 2 && invariants(t), "after reorg");
        check(t.children(t.nodes.get("COO")).get(0).key.equals("TRS"), "TRS is COO's left child");
        System.out.println("All " + passed + " checks passed.");
    }
}
