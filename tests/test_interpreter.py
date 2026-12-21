import unittest
from language.interpreter import run, PrimoraError

class PrimoraInterpreterTests(unittest.TestCase):
    def test_show_text(self):
        self.assertEqual(run('show "Hello, world!"').output, ["Hello, world!"])

    def test_set_and_arithmetic(self):
        result = run('set score to 10\nset total to score + 5\nshow total')
        self.assertEqual(result.output, ["15"])
        self.assertEqual(result.variables["total"], 15)

    def test_ask_and_save(self):
        result = run('ask "Name?" and save as name\nshow "Hi " + name', ["Mia"])
        self.assertEqual(result.output, ["Hi Mia"])

    def test_if_true(self):
        src = 'set age to 20\nif age is at least 18\n show "adult"\nelse\n show "minor"\nend'
        self.assertEqual(run(src).output, ["adult"])

    def test_if_false(self):
        src = 'set age to 15\nif age is at least 18\n show "adult"\nelse\n show "minor"\nend'
        self.assertEqual(run(src).output, ["minor"])

    def test_repeat(self):
        self.assertEqual(run('repeat 3 times\n show "go"\nend').output, ["go"] * 3)

    def test_nested_blocks(self):
        src = 'set n to 2\nrepeat 2 times\n if n is 2\n  show "yes"\n end\nend'
        self.assertEqual(run(src).output, ["yes", "yes"])

    def test_undefined_variable_has_helpful_error(self):
        with self.assertRaisesRegex(PrimoraError, "Set it before using it"):
            run('show unknown')

    def test_rejects_unsafe_expression(self):
        with self.assertRaises(PrimoraError):
            run('show __import__("os")')

    def test_repeat_limit(self):
        with self.assertRaisesRegex(PrimoraError, "whole number"):
            run('repeat -1 times\n show "x"\nend')

    def test_source_size_limit(self):
        with self.assertRaisesRegex(PrimoraError, "50,000 character"):
            run(" " * 50_001)

    def test_block_nesting_limit(self):
        source = "\\n".join(["if true"] * 66 + ['show "x"'] + ["end"] * 66)
        with self.assertRaisesRegex(PrimoraError, "nested too deeply"):
            run(source)

    def test_execution_step_limit(self):
        source = 'repeat 10000 times\\n repeat 10000 times\\n  show "x"\\n end\\nend'
        with self.assertRaisesRegex(PrimoraError, "execution limit"):
            run(source)

    def test_output_size_limit(self):
        source = 'repeat 10000 times\\n show "0123456789abcdef"\\nend'
        with self.assertRaisesRegex(PrimoraError, "output exceeded"):
            run(source)

    def test_input_size_limit(self):
        with self.assertRaisesRegex(PrimoraError, "Input exceeded"):
            run('ask "Name?" and save as name', ["x" * 10_001])

if __name__ == "__main__":
    unittest.main()
