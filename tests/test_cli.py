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
            source.write_text("\n".join(['set name to "PRIMORA"', 'show "Hello, " + name']) + "\n", encoding="utf-8")
            result = subprocess.run([sys.executable, "-m", "primora.cli", "run", str(source)], text=True, capture_output=True, check=False)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout.strip(), "Hello, PRIMORA")


    def test_cli_builds_static_site_from_web_ir(self):
        repo_root = Path(__file__).resolve().parents[1]
        fixture = repo_root / "tests" / "fixtures" / "web-site-v1.json"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            assets = root / "assets"
            assets.mkdir()
            (assets / "hero.webp").write_bytes(b"test-image-data")
            manifest = root / "assets.json"
            manifest.write_text('{"studio-hero":"hero.webp"}', encoding="utf-8")
            output = root / "dist"
            result = subprocess.run(
                [sys.executable, "-m", "primora.cli", "build-web", str(fixture),
                 "--out", str(output), "--assets-dir", str(assets),
                 "--asset-manifest", str(manifest)],
                text=True, capture_output=True, check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Built 3 pages", result.stdout)
            self.assertTrue((output / "index.html").exists())
            self.assertTrue((output / "work" / "index.html").exists())
            self.assertTrue((output / "contact" / "index.html").exists())

    def test_cli_check_does_not_execute_program(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "valid.pri"
            source.write_text('show "valid"\n', encoding="utf-8")
            result = subprocess.run([sys.executable, "-m", "primora.cli", "check", str(source)], text=True, capture_output=True, check=False)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("valid PRIMORA syntax", result.stdout)

if __name__ == "__main__":
    unittest.main()
