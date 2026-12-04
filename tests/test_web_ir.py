import json
import unittest
from pathlib import Path

from language.web_ir import WebIRValidationError, validate_web_ir


FIXTURE = Path(__file__).parent / "fixtures" / "web-site-v1.json"


class WebIRTests(unittest.TestCase):
    def setUp(self):
        self.document = json.loads(FIXTURE.read_text(encoding="utf-8"))

    def test_shared_fixture_is_valid(self):
        self.assertIs(validate_web_ir(self.document), self.document)

    def test_accepts_rich_content_nodes(self):
        self.document["site"]["pages"][0]["blocks"].extend([
            {"kind": "Quote", "text": "Built for everyday.", "citation": "SOLE DISTRICT"},
            {"kind": "List", "ordered": True, "items": ["Leather upper", "Rubber sole"]},
            {"kind": "Divider"}, {"kind": "Badge", "label": "New", "variant": "success"}
        ])
        self.assertIs(validate_web_ir(self.document), self.document)

    def test_rejects_empty_rich_content_list(self):
        self.document["site"]["pages"][0]["blocks"].append({"kind": "List", "items": []})
        with self.assertRaisesRegex(WebIRValidationError, "1..100 list items"):
            validate_web_ir(self.document)

    def test_rejects_unknown_nodes(self):
        self.document["site"]["pages"][0]["blocks"].append({"kind": "RawHTML", "html": "<script>"})
        with self.assertRaisesRegex(WebIRValidationError, "unknown block kind"):
            validate_web_ir(self.document)

    def test_rejects_script_urls(self):
        self.document["site"]["pages"][0]["blocks"].append({"kind": "Link", "label": "Bad", "to": "javascript:alert(1)"})
        with self.assertRaisesRegex(WebIRValidationError, "URL scheme"):
            validate_web_ir(self.document)

    def test_rejects_duplicate_routes(self):
        self.document["site"]["pages"].append(dict(self.document["site"]["pages"][0]))
        with self.assertRaisesRegex(WebIRValidationError, "duplicate page route"):
            validate_web_ir(self.document)

    def test_requires_alt_text_for_non_decorative_image(self):
        self.document["site"]["pages"][0]["blocks"].append({"kind": "Image", "asset": "hero", "decorative": False})
        with self.assertRaisesRegex(WebIRValidationError, "alt"):
            validate_web_ir(self.document)

    def test_rejects_path_traversal(self):
        self.document["site"]["pages"][0]["blocks"].append({"kind": "Link", "label": "Bad", "to": "/../../secret"})
        with self.assertRaisesRegex(WebIRValidationError, "path traversal"):
            validate_web_ir(self.document)

    def test_rejects_css_declaration_injection(self):
        self.document["site"]["pages"][0]["blocks"].append({"kind": "Stack", "direction": "vertical", "gap": "1rem;color:red", "children": []})
        with self.assertRaisesRegex(WebIRValidationError, "numeric CSS length"):
            validate_web_ir(self.document)

    def test_rejects_unsafe_theme_css_value(self):
        self.document["site"]["theme"]["colors"]["primary"] = "red;background:url(https://evil.example)"
        with self.assertRaisesRegex(WebIRValidationError, "hex colour or CSS colour name"):
            validate_web_ir(self.document)


if __name__ == "__main__":
    unittest.main()
