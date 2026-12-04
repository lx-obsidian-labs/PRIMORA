"""Tests for canonical PRIMORA AST v1 parsing."""
import unittest

from language.parser import ParseError, parse


class CanonicalParserTests(unittest.TestCase):
    def test_program_and_literal_spans(self):
        tree = parse('show "hello"')
        self.assertEqual(tree["kind"], "Program")
        self.assertEqual(tree["version"], "1")
        self.assertEqual(tree["body"][0]["kind"], "Show")
        self.assertEqual(tree["body"][0]["value"]["value"], "hello")
        self.assertEqual(tree["body"][0]["span"]["start"], {"line": 1, "column": 1})
        self.assertEqual(tree["body"][0]["value"]["span"]["start"], {"line": 1, "column": 6})

    def test_precedence_and_parentheses(self):
        tree = parse("show (2 + 3) * 4")
        expr = tree["body"][0]["value"]
        self.assertEqual(expr["operator"], "*")
        self.assertEqual(expr["left"]["operator"], "+")
        self.assertEqual(expr["left"]["span"]["start"]["column"], 6)

    def test_nested_blocks(self):
        tree = parse('if true\n repeat 2 times\n  show "ok"\n end\nelse\n show "no"\nend')
        outer = tree["body"][0]
        self.assertEqual(outer["kind"], "If")
        self.assertEqual(outer["then"][0]["kind"], "Repeat")
        self.assertEqual(outer["then"][0]["body"][0]["kind"], "Show")
        self.assertEqual(len(outer["else"]), 1)
        self.assertEqual(outer["span"]["end"]["line"], 7)

    def test_ask_and_set_nodes(self):
        tree = parse('ask "Name?" and save as name\nset total to 2 + 3')
        self.assertEqual(tree["body"][0]["prompt"], "Name?")
        self.assertEqual(tree["body"][0]["target"], "name")
        self.assertEqual(tree["body"][1]["target"], "total")
        self.assertEqual(tree["body"][1]["value"]["operator"], "+")

    def test_natural_comparison(self):
        expr = parse("show 8 is at least 5")["body"][0]["value"]
        self.assertEqual(expr["operator"], ">=")

    def test_rejects_malformed_syntax(self):
        for source in ("else", "end", "if true\nshow 1", "repeat 2 times\nshow 1", "show f(1)", "show a.b", "show 1 < 2 < 3"):
            with self.subTest(source=source):
                with self.assertRaises(ParseError):
                    parse(source)


if __name__ == "__main__":
    unittest.main()
