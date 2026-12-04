import tempfile
import unittest
from pathlib import Path

from language.web_source import WebSourceError, parse_web_source, website_ast_to_ir
from language.web_renderer import build_static_site
from language.web_ir import validate_web_ir

SOURCE = Path(__file__).parent / "fixtures" / "sole-district.pri"


class WebSourceTests(unittest.TestCase):
    def setUp(self):
        self.source = SOURCE.read_text(encoding="utf-8")

    def test_native_website_source_parses_to_ast_v2(self):
        ast = parse_web_source(self.source)
        self.assertEqual(ast["kind"], "WebsiteProgram")
        self.assertEqual(ast["version"], "2")
        self.assertEqual(ast["body"]["name"], "SOLE DISTRICT")

    def test_ast_lowers_to_valid_web_document_ir(self):
        document = website_ast_to_ir(parse_web_source(self.source))
        self.assertEqual(validate_web_ir(document)["site"]["name"], "SOLE DISTRICT")
        self.assertEqual([p["route"] for p in document["site"]["pages"]], ["/", "/shop", "/contact"])

    def test_native_pri_source_builds_real_static_pages(self):
        document = website_ast_to_ir(parse_web_source(self.source))
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "dist"
            result = build_static_site(document, output)
            self.assertEqual(result["pages"], 3)
            home = (output / "index.html").read_text(encoding="utf-8")
            shop = (output / "shop" / "index.html").read_text(encoding="utf-8")
            self.assertIn("<h1>MAKE EVERY STEP COUNT.</h1>", home)
            self.assertIn("District Runner", shop)
            self.assertTrue((output / "sitemap.xml").exists())

    def test_rejects_missing_block_end(self):
        with self.assertRaisesRegex(WebSourceError, "needs 'end'"):
            parse_web_source('site "Broken"\n page "Home" at "/"\n heading 1 "Hello"\nend')

    def test_rejects_unknown_theme(self):
        with self.assertRaisesRegex(WebSourceError, "unknown theme"):
            parse_web_source('site "Broken"\n theme "neon"\n end\n page "Home" at "/"\n end\nend')


if __name__ == "__main__":
    unittest.main()
