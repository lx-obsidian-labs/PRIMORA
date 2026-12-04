"""Structural validation tests for canonical AST execution."""
import copy
import unittest

from language.parser import parse
from language.ast_runtime import execute, PrimoraRuntimeError


class AstValidationTests(unittest.TestCase):
    def setUp(self):
        self.ast = parse('show "safe"')

    def test_rejects_extra_fields(self):
        bad = copy.deepcopy(self.ast)
        bad["body"][0]["source"] = "import os"
        with self.assertRaises(PrimoraRuntimeError):
            execute(bad)

    def test_rejects_invalid_span(self):
        bad = copy.deepcopy(self.ast)
        bad["body"][0]["span"]["start"]["column"] = 0
        with self.assertRaises(PrimoraRuntimeError):
            execute(bad)

    def test_rejects_unknown_operator(self):
        bad = parse("show 1 + 2")
        bad["body"][0]["value"]["operator"] = "eval"
        with self.assertRaises(PrimoraRuntimeError):
            execute(bad)

    def test_rejects_deep_ast(self):
        bad = parse("show 1")
        expr = bad["body"][0]["value"]
        for _ in range(70):
            expr = {"kind": "UnaryExpression", "span": bad["body"][0]["span"], "operator": "+", "operand": expr}
        bad["body"][0]["value"] = expr
        with self.assertRaises(PrimoraRuntimeError):
            execute(bad)


if __name__ == "__main__":
    unittest.main()
