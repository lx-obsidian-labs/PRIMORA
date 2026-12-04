"""Smoke tests for the installed PRIMORA command-line interface."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

class CliTests(unittest.TestCase):
    def test_cli_runs_program_through_canonical_ast_runtime(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "hello.pri"
            source.write_text("\\n".join(['set name to "PRIMORA"', 'show "Hello, " + name']) + "\\n", encoding="utf-8")
            result = subprocess.run([sys.executable, "-m", "primora.cli", "run", str(source)], text=True, capture_output=True, check=False)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout.strip(), "Hello, PRIMORA")

    def test_cli_check_does_not_execute_program(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "valid.pri"
            source.write_text('show "valid"\\n', encoding="utf-8")
            result = subprocess.run([sys.executable, "-m", "primora.cli", "check", str(source)], text=True, capture_output=True, check=False)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("valid PRIMORA syntax", result.stdout)

if __name__ == "__main__":
    unittest.main()
