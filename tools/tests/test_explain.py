"""Tests for packages/grader/educrs_explain.py — one triggering program per rule.

Runs in CPython (any 3.11+) and in Pyodide (tools/tests/run-unittests-pyodide.mjs), so every
rule is proven on the browser's Python too. Assertions never depend on exception messages.
"""
import json
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "packages", "grader"))
import educrs_explain as ex  # noqa: E402
import educrs_grader as g  # noqa: E402

MAIN = "/main.py"


def explain(code):
    try:
        compiled = compile(code, MAIN, "exec", dont_inherit=True)
    except SyntaxError as exc:
        return ex.explain(g.error_info(exc, MAIN), code)
    outcome = g.run(compiled, MAIN)
    assert outcome["error"], f"expected an error from {code!r}"
    return ex.explain(outcome["error"], code)


# (label, program, expected id, expected params subset, expected lineno or None)
CASES = [
    ("smart quotes", "print(“Hi”)", "syntax.smart-quotes", {"char": "“"}, 1),
    ("unterminated string", 'print("Hi)', "syntax.unterminated-string", {"quote": '"'}, 1),
    ("print without brackets (text)", 'print "hi"', "syntax.print-no-parens", {}, 1),
    ("print without brackets (name)", "name = 'x'\nprint name", "syntax.print-no-parens", {}, 2),
    ("missing closing bracket", 'print("Hi"', "syntax.unbalanced-brackets", {"char": "(", "missing": ")"}, 1),
    ("extra closing bracket", 'print("Hi"))', "syntax.unbalanced-brackets", {"char": ")", "missing": "("}, 1),
    ("assignment the wrong way round", '"Ada" = name', "syntax.assign-to-literal", {"name": "name", "value": '"Ada"'}, 1),
    ("keyword as a name", 'class = "A"', "syntax.keyword-name", {"name": "class"}, 1),
    ("space in a name", 'my name = "Ada"', "syntax.bad-name", {"name": "my name", "suggestion": "my_name"}, 1),
    ("name starts with a digit", '2name = "Ada"', "syntax.bad-name", {"name": "2name", "suggestion": "name2"}, 1),
    ("words without quotes", "print(Hello world)", "syntax.missing-quotes", {"text": "Hello world"}, 1),
    ("missing comma", 'name = "x"\nprint("Hi" name)', "syntax.missing-comma", {"left": '"Hi"', "right": "name"}, 2),
    ("something else", "x = = 1", "syntax.generic", {}, 1),
    ("unexpected indent", "x = 1\n  print(x)", "indent.unexpected", {}, 2),
    ("unexpected indent on a line that ends with a colon", "x = 1\n  if x:", "indent.unexpected", {}, 2),
    ("no indent after if", 'if True:\nprint("x")', "indent.expected", {"line": 1}, 2),
    ("no indent after for", "for i in range(3):\nprint(i)", "indent.expected", {"line": 1}, 2),
    ("no indent after def, with a comment and a blank line between", "def f():  # todo\n\n# note\nreturn 1", "indent.expected", {"line": 1}, 4),
    ("inner block not indented further", "if True:\n    if True:  # note\n    print(1)", "indent.expected", {"line": 2}, 3),
    ("indented too little under the inner block", "if True:\n    if True:\n  print(1)", "indent.expected", {"line": 2}, 3),
    ("nothing after the colon", "x = 1\nif x:", "indent.expected", {"line": 2}, 2),
    ("capital letter (builtin)", 'Print("hi")', "name.case", {"name": "Print", "suggestion": "print"}, 1),
    ("capital letter (variable)", 'name = "Ada"\nprint(Name)', "name.case", {"name": "Name", "suggestion": "name"}, 2),
    ("used before assignment", 'print(name)\nname = "Ada"', "name.before-assign", {"name": "name", "line": 2}, 1),
    ("typo in a variable", 'name = "Ada"\nprint(nmae)', "name.typo", {"name": "nmae", "suggestion": "name"}, 2),
    ("typo in print", 'pritn("x")', "name.typo", {"name": "pritn", "suggestion": "print"}, 1),
    ("typo in a called builtin", 'n = lne("abc")', "name.typo", {"name": "lne", "suggestion": "len"}, 1),
    ("letters of True swapped", "ok = Ture", "name.typo", {"name": "Ture", "suggestion": "True"}, 1),
    ("text without quotes", "print(Hello)", "name.missing-quotes", {"name": "Hello"}, 1),
    ("unknown name", "x = foo", "name.undefined", {"name": "foo"}, 1),
    ("print replaced by a value", 'print = "hello"\nprint("hi")', "type.shadowed-builtin", {"name": "print", "line": 1}, 2),
    ("text + number", 'print("Age: " + 5)', "type.text-plus-number", {"text": '"Age: "', "number": "5"}, 1),
    ("number + text", 'print(5 + " apples")', "type.text-plus-number", {"text": '" apples"', "number": "5"}, 1),
    ("text + number variable", 'age = 5\nprint("Age: " + age)', "type.text-plus-number", {"text": '"Age: "', "number": "age"}, 2),
    ("text variable + number", 'age = str(7)\nnext_year = age + 1', "type.text-plus-number", {"text": "age", "number": "1"}, 2),
    ("text += number", 'line = "Total: "\nline += 3 * 4', "type.text-plus-number", {"text": "line", "number": "3 * 4"}, 2),
    ("text + loop counter", 'for i in range(3):\n    print("Line " + i)', "type.text-plus-number", {"text": '"Line "', "number": "i"}, 2),
    ("text + a count", 'word = "banana"\nprint("a: " + word.count("a"))', "type.text-plus-number", {"number": 'word.count("a")'}, 2),
    ("text + a sum", 'print("Total: " + sum([1, 2]))', "type.text-plus-number", {"number": "sum([1, 2])"}, 1),
    ("text + running total",'total = 0\ntotal = total + 5\nprint("Sum: " + total)', "type.text-plus-number", {"number": "total"}, 3),
    ("int() of words", 'n = int("abc")', "value.not-an-int", {"value": '"abc"'}, 1),
    ("int() of a decimal", 'price = "3.5"\nn = int(price)', "value.not-an-int", {"value": "price"}, 2),
    ("float() of words", 'x = float("ten")', "value.not-a-float", {"value": '"ten"'}, 1),
    ("int() around float() of words", 'n = int(float("abc"))', "value.not-a-float", {"value": '"abc"'}, 1),
    ("divide by zero", "x = 1 / 0", "runtime.zero-division", {"divisor": "0"}, 1),
    ("divide by a variable that is zero", "count = 0\nprint(10 / count)", "runtime.zero-division", {"divisor": "count"}, 2),
    ("remainder by an expression, over two lines", "a = 2\nprint(7 %\n      (a - a))", "runtime.zero-division", {"divisor": "a - a"}, 2),
    ("the same divisor three times", "n = 0\nprint(6 / n, 6 // n, 6 % n)", "runtime.zero-division", {"divisor": "n"}, 2),
    ("divide and assign", "n = 5\nn //= 0", "runtime.zero-division", {"divisor": "0"}, 2),
    ("only the line that failed is looked at", "a = 1\nb = 0\nprint(6 / a)\nprint(6 / b)", "runtime.zero-division", {"divisor": "b"}, 4),
    # A long loop that ends, not `while True`: if the limit breaks, this test fails instead of hanging.
    ("printing without end", 'for i in range(100000):\n    print("again")', "runtime.too-much-output", {"limit": g.OUTPUT_LIMIT}, 2),
    ("other runtime error", "x = [1, 2][5]", "runtime.generic", {"type": "IndexError"}, 1),
]


class ExplainRules(unittest.TestCase):
    def test_cases(self):
        for label, code, eid, params, lineno in CASES:
            with self.subTest(label):
                r = explain(code)
                self.assertEqual(r["id"], eid, f"{label}: {r}")
                for k, v in params.items():
                    self.assertEqual(r["params"].get(k), v, f"{label}: param {k} in {r}")
                if lineno is not None:
                    self.assertEqual(r["lineno"], lineno, label)

    def test_every_rule_has_a_triggering_program(self):
        self.assertEqual({eid for _, _, eid, _, _ in CASES}, set(ex.IDS))


class NoFalseAlarms(unittest.TestCase):
    def test_adjacent_strings_are_valid_python(self):
        # "a" "b" is implicit concatenation: not an error, so nothing to explain.
        compile('print("a" "b")', MAIN, "exec")

    def test_lowercase_unknown_name_inside_expression_is_not_called_text(self):
        r = explain('print("Hello" + nam)')
        self.assertIn(r["id"], {"name.undefined", "name.typo"})
        self.assertNotEqual(r["id"], "name.missing-quotes")

    def test_typo_is_not_reported_for_distant_names(self):
        r = explain('apple = 1\nprint(zebra)')
        self.assertNotEqual(r["id"], "name.typo")

    def test_smart_apostrophe_inside_a_valid_string_is_fine(self):
        compile('print("it’s fine")', MAIN, "exec")

    # ---- name.typo (v2): candidates are the learner's names and a few common builtins
    def test_no_builtin_is_suggested_for_a_name_that_is_not_called(self):
        # These used to get "Did you mean vars?", "... sum?", "... hex?": every builtin was a candidate.
        for code in ('planet = "Mars"\nprint(Mars)', "print(num)", "x = hep", "print(lne)"):
            with self.subTest(code):
                self.assertNotEqual(explain(code)["id"], "name.typo")

    def test_uncommon_builtins_are_not_suggested_even_when_called(self):
        for code in ("hep()", "x = var()", "he(255)"):
            with self.subTest(code):
                self.assertNotEqual(explain(code)["id"], "name.typo")

    def test_words_near_true_false_none_are_not_typos(self):
        for code in ("print(Done)", "print(Nine)", "x = Tree", "x = Fals"):
            with self.subTest(code):
                self.assertNotEqual(explain(code)["id"], "name.typo")

    def test_own_name_is_preferred_to_a_builtin(self):
        # `ln` is one letter away from the learner's `lon` and from the builtin `len`.
        r = explain("def lon(x):\n    return x\nln(1)")
        self.assertEqual((r["id"], r["params"]["suggestion"]), ("name.typo", "lon"))

    # ---- type.text-plus-number: silent unless the source shows text on one side and a number on the other
    def test_plus_between_other_things_is_not_text_plus_number(self):
        for code in ('print("a" + [1])', 'a = "1"\nb = [1]\nprint(a + b)', "print(1 + None)", 'print(len(5), "a" + "b")'):
            with self.subTest(code):
                r = explain(code)
                self.assertEqual((r["id"], r["params"]), ("runtime.generic", {"type": "TypeError"}))

    def test_text_plus_number_on_another_line_is_not_blamed(self):
        r = explain('if False:\n    print("a" + 1)\nprint(len(5))')
        self.assertEqual((r["id"], r["lineno"]), ("runtime.generic", 3))

    def test_a_name_given_text_and_a_number_is_not_guessed(self):
        r = explain('age = 5\nage = "five"\nprint("Age: " + age + 1)')
        self.assertEqual(r["id"], "runtime.generic")

    def test_names_bound_in_other_ways_are_not_guessed(self):
        programs = (
            'def join(a, b):\n    return a + b\njoin("a", 1)',  # parameters
            'name = "Ada"\ndef show(name):\n    print(name + 1)\nshow([1])',  # a parameter hides the text of the same name
            'a, b = "x", 1\nprint(a + b)',  # unpacking
            'for ch in ["x"]:\n    print("a" + ch + [1])',  # only a range() loop counts numbers: "a" + ch is fine
            'x = "a"\nfor x in [[1]]:\n    print(x + 1)',  # ... also when the name held text before
            'n = 2\nn *= "ab"\nprint(n + "c" + [1])',  # *= turned the number into text: n + "c" is fine
        )
        for code in programs:
            with self.subTest(code):
                self.assertEqual(explain(code)["id"], "runtime.generic")

    def test_a_reused_builtin_name_is_not_trusted(self):
        # The learner's `str` makes a list here, so `str("ab") + 1` is not text + number.
        code = 'str = list\nprint(str("ab") + 1)'
        self.assertEqual(explain(code)["id"], "type.shadowed-builtin")
        self.assertIsNone(ex._text_plus_number(code, 2))

    # ---- runtime.zero-division: names the divisor only when the source leaves no doubt
    def test_two_different_divisors_on_one_line_are_not_guessed(self):
        r = explain("a = 0\nb = 1\nprint(1 / b, 1 / a)")
        self.assertEqual((r["id"], r["params"]), ("runtime.generic", {"type": "ZeroDivisionError"}))

    def test_a_division_by_a_plain_number_is_not_blamed(self):
        # ... nor a line without a division sign, nor "%" used to fill in a text.
        for code in ("print(10 / 2, divmod(1, 0))", "print(divmod(1, 0))", 'n = 0\nprint("%d left" % n, pow(0, -1))'):
            with self.subTest(code):
                self.assertEqual(explain(code)["id"], "runtime.generic")

    # ---- value.not-an-int / value.not-a-float
    def test_other_value_errors_are_not_blamed_on_int_or_float(self):
        for code in ("[1, 2].index(5)", 'int("zz", 16)', 'print(int("abc"), float("abc"))', 'int = float\nint("abc")'):
            with self.subTest(code):
                r = explain(code)
                self.assertEqual((r["id"], r["params"]), ("runtime.generic", {"type": "ValueError"}))

    # ---- indent.expected
    def test_other_indentation_errors_are_not_called_a_missing_indent(self):
        for code in ("x = 1\n  print(x)", "x = 1\n  if x:\n      pass", "if True:\n    x = 1\n  y = 2"):
            with self.subTest(code):
                self.assertEqual(explain(code)["id"], "indent.unexpected")

    # ---- runtime.too-much-output
    def test_a_learner_class_with_the_same_name_is_not_the_output_limit(self):
        r = explain("class OutputLimitExceeded(Exception):\n    pass\nraise OutputLimitExceeded(5)")
        self.assertEqual(r["id"], "runtime.generic")


class Messages(unittest.TestCase):
    """Every rule has English wording, and the wording only uses parameters the rule provides."""

    @classmethod
    def setUpClass(cls):
        with open(os.path.join(ROOT, "packages", "i18n", "locales", "en.json"), encoding="utf-8") as f:
            cls.en = json.load(f)

    def test_every_id_has_a_message(self):
        missing = [i for i in ex.IDS if f"explain.{i}" not in self.en]
        self.assertEqual(missing, [])

    def test_placeholders_exist_in_params(self):
        for label, code, eid, _, _ in CASES:
            with self.subTest(label):
                r = explain(code)
                needed = set(re.findall(r"\{(\w+)\}", self.en[f"explain.{eid}"]))
                self.assertLessEqual(needed, set(r["params"]), f"{eid} message needs {needed}, rule gives {set(r['params'])}")

    def test_no_orphan_messages(self):
        orphans = [k for k in self.en if k.startswith("explain.") and k[len("explain."):] not in ex.IDS]
        self.assertEqual(orphans, [])


if __name__ == "__main__":
    unittest.main()
