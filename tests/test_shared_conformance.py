"""Shared PRIMORA v0.1 conformance corpus for the Python reference runtime."""
import json
import unittest
from pathlib import Path

from language.interpreter import PrimoraError, run

CASES = json.loads((Path(__file__).parent / "conformance" / "cases.json").read_text(encoding="utf-8"))


class SharedConformanceTests(unittest.TestCase):
    def test_shared_programs(self):
        for case in CASES:
            with self.subTest(case=case["name"]):
                if case.get("error"):
                    with self.assertRaises(PrimoraError):
                        run(case["source"], case.get("inputs", []))
                else:
                    result = run(case["source"], case.get("inputs", []))
                    self.assertEqual(result.output, case.get("output", []), case["name"])
                    for name, value in case.get("variables", {}).items():
                        self.assertEqual(result.variables[name], value, case["name"])


if __name__ == "__main__":
    unittest.main()
