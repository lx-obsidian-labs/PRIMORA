"""Twenty acceptance and adversarial regression tests for PRIMORA Draft 0.1.

These tests intentionally include specification gaps. A failing test is evidence
that the current prototype does not yet meet the expected language behaviour.
"""
import unittest

from language.interpreter import PrimoraError, run


class PrimoraTwentyTestApproach(unittest.TestCase):
    def test_01_displays_text(self):
        self.assertEqual(run('show "Hello, PRIMORA!"').output, ["Hello, PRIMORA!"])

    def test_02_assigns_and_adds_numbers(self):
        result = run("set score to 10\nset total to score + 5\nshow total")
        self.assertEqual(result.output, ["15"])

    def test_03_respects_parentheses(self):
        self.assertEqual(run("show (2 + 3) * 4").output, ["20"])

    def test_04_evaluates_natural_language_comparison(self):
        src = 'set age to 18\nif age is at least 18\n show "adult"\nend'
        self.assertEqual(run(src).output, ["adult"])

    def test_05_does_not_rewrite_comparison_words_inside_text(self):
        self.assertEqual(run('show "is at least true false"').output, ["is at least true false"])

    def test_06_reads_and_saves_user_input(self):
        result = run('ask "Name?" and save as name\nshow "Hello " + name', ["Ava"])
        self.assertEqual(result.output, ["Hello Ava"])

    def test_07_runs_true_if_branch(self):
        src = 'set age to 21\nif age is greater than 18\n show "yes"\nend'
        self.assertEqual(run(src).output, ["yes"])

    def test_08_runs_else_branch(self):
        src = 'set age to 15\nif age is at least 18\n show "adult"\nelse\n show "minor"\nend'
        self.assertEqual(run(src).output, ["minor"])

    def test_09_supports_nested_blocks(self):
        src = 'repeat 2 times\n if 2 is 2\n  show "nested"\n end\nend'
        self.assertEqual(run(src).output, ["nested", "nested"])

    def test_10_repeats_exact_number_of_times(self):
        self.assertEqual(run('repeat 3 times\n show "go"\nend').output, ["go"] * 3)

    def test_11_zero_repetitions_run_zero_times(self):
        self.assertEqual(run('repeat 0 times\n show "never"\nend').output, [])

    def test_12_supports_true_boolean_literal(self):
        self.assertEqual(run("show true").output, ["True"])

    def test_13_supports_false_boolean_literal(self):
        self.assertEqual(run("show false").output, ["False"])

    def test_14_rejects_undefined_variables_clearly(self):
        with self.assertRaisesRegex(PrimoraError, "Set it before using it"):
            run("show missing_value")

    def test_15_rejects_import_and_function_calls(self):
        with self.assertRaises(PrimoraError):
            run('show __import__("os")')

    def test_16_rejects_attribute_access(self):
        with self.assertRaises(PrimoraError):
            run('show (1).__class__')

    def test_17_rejects_subscript_access(self):
        with self.assertRaises(PrimoraError):
            run('show "text"[0]')

    def test_18_reports_division_by_zero_as_language_error(self):
        with self.assertRaisesRegex(PrimoraError, "couldn't calculate"):
            run("show 10 / 0")

    def test_19_rejects_malformed_assignment(self):
        with self.assertRaisesRegex(PrimoraError, "write this as"):
            run("set score 10")

    def test_20_rejects_unclosed_conditional_block(self):
        with self.assertRaisesRegex(PrimoraError, "needs 'end'"):
            run('if 1 is 1\n show "unfinished"')


if __name__ == "__main__":
    unittest.main()
