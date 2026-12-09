"""Tests for the logic-audit checker. Run with: python3 -m unittest discover -s tests"""

import io
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skills" / "logic-audit" / "references"))

import logic_check as lc  # noqa: E402

# The 15 valid standard-form syllogisms under the Boolean reading (with their traditional names).
BOOLEAN_VALID = {
    "AAA-1", "EAE-1", "AII-1", "EIO-1",  # Barbara Celarent Darii Ferio
    "AEE-2", "EAE-2", "AOO-2", "EIO-2",  # Camestres Cesare Baroko Festino
    "AII-3", "IAI-3", "EIO-3", "OAO-3",  # Datisi Disamis Ferison Bokardo
    "AEE-4", "IAI-4", "EIO-4",           # Camenes Dimaris Fresison
}
# The traditional reading adds 9 forms that need existential import.
ARISTOTELIAN_EXTRA = {"AAI-1", "EAO-1", "AEO-2", "EAO-2", "AAI-3", "EAO-3", "AAI-4", "AEO-4", "EAO-4"}


class PropositionalTest(unittest.TestCase):
    def valid(self, premises, conclusion):
        return lc.check_argument(premises, conclusion)["valid"]

    def test_valid_forms(self):
        self.assertTrue(self.valid(["p -> q", "p"], "q"))                 # modus ponens
        self.assertTrue(self.valid(["p -> q", "~q"], "~p"))               # modus tollens
        self.assertTrue(self.valid(["p -> q", "q -> r"], "p -> r"))       # hypothetical syllogism
        self.assertTrue(self.valid(["p | q", "~p"], "q"))                 # disjunctive syllogism
        self.assertTrue(self.valid(["(p -> q) & (r -> s)", "p | r"], "q | s"))  # constructive dilemma

    def test_invalid_forms_give_counterexample(self):
        res = lc.check_argument(["p -> q", "q"], "p")                    # affirming the consequent
        self.assertFalse(res["valid"])
        self.assertEqual(res["counterexample"], {"p": False, "q": True})
        self.assertFalse(self.valid(["p -> q", "~p"], "~q"))              # denying the antecedent
        self.assertFalse(self.valid(["p | q", "p"], "~q"))                # inclusive or is not exclusive

    def test_equivalences(self):
        self.assertTrue(self.valid(["~(p & q)"], "~p | ~q"))             # De Morgan
        self.assertTrue(self.valid(["p -> q"], "~q -> ~p"))              # transposition
        self.assertFalse(self.valid(["p -> q"], "q -> p"))               # converse is not equivalent

    def test_precedence_and_associativity(self):
        # ~ binds tighter than &, & tighter than |, | tighter than ->, and -> groups to the right.
        self.assertEqual(lc.parse("~p & q"), ("and", ("not", ("var", "p")), ("var", "q")))
        self.assertEqual(lc.parse("p | q & r"), ("or", ("var", "p"), ("and", ("var", "q"), ("var", "r"))))
        self.assertEqual(lc.parse("p -> q -> r"), ("imp", ("var", "p"), ("imp", ("var", "q"), ("var", "r"))))

    def test_consistency(self):
        self.assertFalse(lc.check_argument(["p -> q", "q -> ~p", "p"], None)["consistent"])
        self.assertTrue(lc.check_argument(["p -> q", "~p"], None)["consistent"])

    def test_inconsistent_premises_are_flagged(self):
        res = lc.check_argument(["p", "~p"], "q")
        self.assertTrue(res["valid"])
        self.assertTrue(res["premises_inconsistent"])
        self.assertIn("矛盾", lc.describe_prop(res))

    def test_bad_input(self):
        for text in ["p ->", "(p & q", "p q", "p % q", ""]:
            with self.assertRaises(lc.ParseError, msg=text):
                lc.parse(text)


class SyllogismTest(unittest.TestCase):
    def test_boolean_valid_forms_match_the_fifteen(self):
        self.assertEqual(set(lc.valid_forms()), BOOLEAN_VALID)

    def test_aristotelian_adds_nine(self):
        self.assertEqual(set(lc.valid_forms(aristotelian=True)), BOOLEAN_VALID | ARISTOTELIAN_EXTRA)

    def fallacies(self, form, **kw):
        return {v["fallacy"] for v in lc.check_syllogism(form, **kw)["violations"]}

    def test_named_fallacies(self):
        self.assertIn("中项不周延", self.fallacies("AAA-2"))
        self.assertIn("大项不当周延", self.fallacies("AEE-1"))
        self.assertIn("小项不当周延", self.fallacies("AAA-3"))
        self.assertIn("排斥前提", self.fallacies("EEE-1"))
        self.assertIn("从否定前提推肯定结论", self.fallacies("EII-1"))
        self.assertEqual(self.fallacies("AEO-2"), {"存在谬误"})
        self.assertEqual(self.fallacies("AEO-2", aristotelian=True), set())

    def test_form_parsing(self):
        self.assertEqual(lc.check_syllogism(" eio-3 ")["form"], "EIO-3")
        for bad in ["AAA", "AAA-5", "AXA-1", "AAAA-1"]:
            with self.assertRaises(lc.ParseError, msg=bad):
                lc.check_syllogism(bad)


class CliTest(unittest.TestCase):
    def run_cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = lc.main(list(args))
        return code, out.getvalue(), err.getvalue()

    def test_prop_cli(self):
        code, out, _ = self.run_cli("prop", "p -> q", "q", "--then", "p")
        self.assertEqual(code, 0)
        self.assertIn("无效", out)
        self.assertIn("p=F q=T", out)

    def test_syllogism_cli_and_errors(self):
        code, out, _ = self.run_cli("syllogism", "--list")
        self.assertEqual(code, 0)
        self.assertIn("15 个有效式", out)
        code, _, err = self.run_cli("prop", "p &")
        self.assertEqual(code, 2)
        self.assertIn("输入有误", err)


if __name__ == "__main__":
    unittest.main()
