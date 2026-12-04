import json
import tempfile
import unittest
from pathlib import Path

from language.web_renderer import build_static_site
from language.web_ir import WebIRValidationError

FIXTURE = Path(__file__).parent / "fixtures" / "web-site-v1.json"


class WebRendererTests(unittest.TestCase):
    def setUp(self):
        self.document = json.loads(FIXTURE.read_text(encoding="utf-8"))

    def test_builds_multi_page_semantic_static_site(self):
        with tempfile.TemporaryDirectory() as temp:
            assets = Path(temp) / "source-assets"
            assets.mkdir()
            (assets / "hero.webp").write_bytes(b"fake-webp-content")
            output = Path(temp) / "dist"
            result = build_static_site(self.document, output, asset_manifest={"studio-hero": "hero.webp"}, assets_dir=assets)
            self.assertEqual(result["pages"], 3)
            home = (output / "index.html").read_text(encoding="utf-8")
            work = (output / "work" / "index.html").read_text(encoding="utf-8")
            self.assertIn("<h1>Build something remarkable.</h1>", home)
            self.assertIn('aria-label="Main navigation"', home)
            self.assertIn('href="/work"', home)
            self.assertIn("<h1>Selected work</h1>", work)
            self.assertTrue((output / "styles.css").exists())
            self.assertTrue((output / "sitemap.xml").exists())

    def test_renders_rich_content_nodes(self):
        self.document["site"]["pages"][0]["blocks"].extend([
            {"kind": "Quote", "text": "Comfort first.", "citation": "Our promise"},
            {"kind": "List", "ordered": True, "items": ["Cushioned sole", "Breathable upper"]},
            {"kind": "Divider"}, {"kind": "Badge", "label": "New arrival", "variant": "success"}
        ])
        with tempfile.TemporaryDirectory() as temp:
            assets = Path(temp) / "assets"; assets.mkdir(); (assets / "hero.webp").write_bytes(b"fake")
            output = Path(temp) / "dist"
            build_static_site(self.document, output, asset_manifest={"studio-hero": "hero.webp"}, assets_dir=assets)
            rendered = (output / "index.html").read_text(encoding="utf-8")
            self.assertIn("<blockquote>", rendered)
            self.assertIn('<ol class="content-list">', rendered)
            self.assertIn("New arrival", rendered)
            self.assertIn('<hr class="divider">', rendered)

    def test_escapes_text_and_rejects_unresolved_internal_routes(self):
        self.document["site"]["pages"][0]["blocks"].append({"kind": "Heading", "level": 2, "text": "<script>alert(1)</script>"})
        with tempfile.TemporaryDirectory() as temp:
            assets = Path(temp) / "assets"; assets.mkdir()
            (assets / "hero.webp").write_bytes(b"fake")
            output = Path(temp) / "dist"
            build_static_site(self.document, output, asset_manifest={"studio-hero": "hero.webp"}, assets_dir=assets)
            rendered = (output / "index.html").read_text(encoding="utf-8")
            self.assertIn("&lt;script&gt;", rendered)
            self.assertNotIn("<script>alert", rendered)

    def test_unresolved_internal_route_fails_build(self):
        self.document["site"]["pages"][0]["blocks"].append({"kind": "Link", "label": "Missing", "to": "/missing"})
        with tempfile.TemporaryDirectory() as temp:
            assets = Path(temp) / "assets"; assets.mkdir()
            (assets / "hero.webp").write_bytes(b"fake")
            with self.assertRaisesRegex(WebIRValidationError, "does not resolve"):
                build_static_site(self.document, Path(temp) / "dist", asset_manifest={"studio-hero": "hero.webp"}, assets_dir=assets)

    def test_missing_image_asset_fails_build(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaisesRegex(WebIRValidationError, "not present in the asset manifest"):
                build_static_site(self.document, Path(temp) / "dist")

    def test_asset_path_traversal_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaisesRegex(WebIRValidationError, "must stay inside"):
                build_static_site(self.document, Path(temp) / "dist", asset_manifest={"studio-hero": "../outside.webp"}, assets_dir=temp)


if __name__ == "__main__":
    unittest.main()
