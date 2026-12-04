"""Conformance tests for the canonical AST evaluator."""
import json
import unittest
from pathlib import Path

from language.parser import parse, ParseError
from language.ast_runtime import execute, PrimoraRuntimeError

CASES = json.loads((Path(__file__).parent / "conformance" / "cases.json").read_text(encoding="utf-8"))
NUMERIC_CASES = json.loads((Path(__file__).parent / "conformance" / "numeric_cases.json").read_text(encoding="utf-8"))


class AstRuntimeTests(unittest.TestCase):
    def test_shared_corpus_runs_from_ast(self):
        for case in CASES:
            with self.subTest(case=case["name"]):
                if case.get("error"):
                    with self.assertRaises((PrimoraRuntimeError, ParseError)):
                        execute(parse(case["source"]), case.get("inputs", []))
                else:
                    result = execute(parse(case["source"]), case.get("inputs", []))
                    self.assertEqual(result.output, case.get("output", []), case["name"])
                    for name, value in case.get("variables", {}).items():
                        self.assertEqual(result.variables[name], value, case["name"])

    def test_portable_numeric_corpus(self):
        for case in NUMERIC_CASES:
            with self.subTest(case=case["name"]):
                if case.get("error"):
                    with self.assertRaises(PrimoraRuntimeError):
                        execute(parse(case["source"]))
                else:
                    self.assertEqual(execute(parse(case["source"])).output, case["output"])

    def test_eager_boolean_semantics(self):
        ast = parse('set seen to 0\nif false and (1 / 0 == 0)\n show "no"\nend')
        with self.assertRaises(PrimoraRuntimeError):
            execute(ast)

    def test_remainder_sign_matches_javascript(self):
        ast = parse("show -5 % 3")
        self.assertEqual(execute(ast).output, ["-2"])

    def test_rejects_unknown_ast_node(self):
        ast = parse("show 1")
        ast["body"][0]["kind"] = "ExecuteSource"
        with self.assertRaises(PrimoraRuntimeError):
            execute(ast)


if __name__ == "__main__":
    unittest.main()
