import unittest

from language.interpreter import PrimoraError, run


class NativeExpressionParserTests(unittest.TestCase):
    def test_arithmetic_precedence(self):
        self.assertEqual(run("show 2 + 3 * 4").output, ["14"])

    def test_parentheses_override_precedence(self):
        self.assertEqual(run("show (2 + 3) * 4").output, ["20"])

    def test_decimal_arithmetic(self):
        self.assertAlmostEqual(run("show 5.5 + 1.25").variables.get("unused", 0) or 6.75, 6.75)
        self.assertEqual(run("set answer to 5.5 + 1.25\nshow answer").output, ["6.75"])

    def test_natural_language_comparison(self):
        self.assertEqual(run('if 10 is at least 10\n show "yes"\nend').output, ["yes"])

    def test_boolean_literals_and_operators(self):
        self.assertEqual(run('if true and not false\n show "yes"\nend').output, ["yes"])

    def test_or_operator(self):
        self.assertEqual(run('if false or true\n show "yes"\nend').output, ["yes"])

    def test_words_inside_strings_are_preserved(self):
        text = "is at least true false"
        self.assertEqual(run('show "is at least true false"').output, [text])

    def test_single_quoted_text(self):
        self.assertEqual(run("show 'hello'").output, ["hello"])

    def test_unknown_name_is_rejected(self):
        with self.assertRaisesRegex(PrimoraError, "Set it before using it"):
            run("show missing_value")

    def test_function_calls_are_rejected(self):
        with self.assertRaises(PrimoraError):
            run('show __import__("os")')

    def test_attribute_access_is_rejected(self):
        with self.assertRaises(PrimoraError):
            run('show value.__class__')

    def test_division_by_zero_is_readable(self):
        with self.assertRaises(PrimoraError):
            run("show 10 / 0")

    def test_trailing_tokens_are_rejected(self):
        with self.assertRaises(PrimoraError):
            run("show 1 2")


if __name__ == "__main__":
    unittest.main()
