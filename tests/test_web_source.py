import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

from language.web_source import WebSourceError, parse_web_source, website_ast_to_ir
from language.web_renderer import build_static_site
from language.web_ir import validate_web_ir
from primora.cli import main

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
            self.assertIn('property="og:title"', home)
            self.assertIn('name="description"', home)
            self.assertIn("Discover SOLE DISTRICT footwear", home)
            self.assertIn("Main navigation", home)
            self.assertIn("Main navigation", shop)
            self.assertIn("Browse shoes", (output / "contact" / "index.html").read_text(encoding="utf-8"))
            self.assertTrue((output / "sitemap.xml").exists())

    def test_cli_check_accepts_native_website_source(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "store.pri"
            path.write_text(self.source, encoding="utf-8")
            output = StringIO()
            with redirect_stdout(output):
                code = main(["check", str(path)])
            self.assertEqual(code, 0)
            self.assertIn("Website AST v2", output.getvalue())

    def test_cli_build_web_accepts_native_pri_source(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "store.pri"
            path.write_text(self.source, encoding="utf-8")
            output = Path(temp) / "dist"
            with redirect_stdout(StringIO()):
                code = main(["build-web", str(path), "--out", str(output)])
            self.assertEqual(code, 0)
            self.assertTrue((output / "index.html").exists())
            self.assertTrue((output / "shop" / "index.html").exists())

    def test_rejects_missing_block_end(self):
        with self.assertRaisesRegex(WebSourceError, "needs 'end'"):
            parse_web_source('site "Broken"\n page "Home" at "/"\n heading 1 "Hello"\nend')

    def test_rejects_unknown_theme(self):
        with self.assertRaisesRegex(WebSourceError, "unknown theme"):
            parse_web_source('site "Broken"\n theme "neon"\n end\n page "Home" at "/"\n end\nend')


    def test_rejects_duplicate_routes(self):
        source = 'site "Broken"\n page "Home" at "/"\n end\n page "Again" at "/"\n end\nend'
        with self.assertRaisesRegex(WebSourceError, "routes must be unique"):
            parse_web_source(source)

    def test_rejects_unsafe_route_segments(self):
        source = 'site "Broken"\n page "Home" at "/../admin"\n end\nend'
        with self.assertRaisesRegex(WebSourceError, "URL-safe"):
            parse_web_source(source)

    def test_rejects_dangling_internal_links(self):
        source = 'site "Broken"\n page "Home" at "/"\n button "Go" to "/missing"\n end\nend'
        with self.assertRaisesRegex(WebSourceError, "does not match a page route"):
            parse_web_source(source)

    def test_rejects_unknown_and_malformed_theme_tokens(self):
        for token, color in [("neon", "#FFFFFF"), ("primary", "red"), ("primary", "#FFF")]:
            source = f'site "Broken"\n theme "minimal"\n color {token} "{color}"\n end\n page "Home" at "/"\n end\nend'
            with self.subTest(token=token, color=color), self.assertRaises(WebSourceError):
                parse_web_source(source)


    def test_renderer_emits_search_and_social_metadata(self):
        source = 'site "Meta"\n page "Home" at "/"\n description "A clear summary."\n canonical "https://example.com/"\n heading 1 "Hello"\n end\nend'
        document = website_ast_to_ir(parse_web_source(source))
        with tempfile.TemporaryDirectory() as temp:
            build_static_site(document, temp)
            html = (Path(temp) / "index.html").read_text(encoding="utf-8")
            self.assertIn('name="description" content="A clear summary."', html)
            self.assertIn('property="og:title"', html)
            self.assertIn('property="og:description" content="A clear summary."', html)
            self.assertIn('name="twitter:card" content="summary"', html)
            self.assertIn('rel="canonical" href="https://example.com/"', html)

    def test_page_metadata_lowers_to_ir_without_rendering_as_content(self):
        source = 'site "Meta"\n page "Home" at "/"\n description "A clear summary."\n canonical "https://example.com/"\n heading 1 "Hello"\n end\nend'
        page = website_ast_to_ir(parse_web_source(source))["site"]["pages"][0]
        self.assertEqual(page["description"], "A clear summary.")
        self.assertEqual(page["canonicalUrl"], "https://example.com/")
        self.assertEqual([block["kind"] for block in page["blocks"]], ["Heading"])

    def test_rejects_relative_canonical_url(self):
        source = 'site "Meta"\n page "Home" at "/"\n canonical "/home"\n end\nend'
        with self.assertRaisesRegex(WebSourceError, "absolute HTTP"):
            parse_web_source(source)

    def test_parameterized_components_expand_into_web_ir(self):
        source = """site "Component Shop"
    component "StoreHeader" (brand, shop_route)
        header "{{brand}}"
            nav
                link "Shop" to "{{shop_route}}"
            end
        end
    end
    page "Home" at "/"
        use "StoreHeader" brand "SOLE DISTRICT" shop_route "/shop"
        heading 1 "Welcome"
    end
    page "Shop" at "/shop"
        heading 1 "Shoes"
    end
end"""
        document = website_ast_to_ir(parse_web_source(source))
        header = document["site"]["pages"][0]["blocks"][0]
        self.assertEqual(header["kind"], "Header")
        self.assertEqual(header["brand"], "SOLE DISTRICT")
        self.assertEqual(header["children"][0]["children"][0]["to"], "/shop")

    def test_component_properties_are_required_and_exact(self):
        source = """site "Component Shop"
    component "Greeting" (name)
        heading 1 "Hello {{name}}"
    end
    page "Home" at "/"
        use "Greeting" wrong "World"
    end
end"""
        with self.assertRaisesRegex(WebSourceError, "properties mismatch"):
            parse_web_source(source)

    def test_unknown_component_is_rejected(self):
        with self.assertRaisesRegex(WebSourceError, "unknown component"):
            parse_web_source('site "X"\n page "Home" at "/"\n use "Missing"\n end\nend')

    def test_component_placeholders_must_be_defined(self):
        source = """site "Component Shop"
    component "Greeting" (name)
        heading 1 "Hello {{missing}}"
    end
    page "Home" at "/"
        use "Greeting" name "World"
    end
end"""
        with self.assertRaisesRegex(WebSourceError, "missing component property"):
            website_ast_to_ir(parse_web_source(source))
    def test_component_expansion_rejects_dangling_internal_links(self):
        source = """site "Component Shop"
    component "BadFooter" (target)
        footer
            link "Broken" to "{{target}}"
        end
    end
    page "Home" at "/"
        use "BadFooter" target "/missing"
    end
end"""
        with self.assertRaisesRegex(WebSourceError, "component-expanded link target"):
            website_ast_to_ir(parse_web_source(source))
if __name__ == "__main__":
    unittest.main()
    def test_typed_component_properties_validate_values(self):
        valid = """site "Typed"
    component "Info" (label: text, amount: number, active: boolean, target: route)
        card "{{label}}"
            text "{{amount}} {{active}}"
            link "Open" to "{{target}}"
        end
    end
    page "Home" at "/"
        use "Info" label "Orders" amount "12.5" active "true" target "/"
    end
end"""
        block = website_ast_to_ir(parse_web_source(valid))["site"]["pages"][0]["blocks"][0]
        self.assertEqual(block["title"], "Orders")
        self.assertEqual(block["children"][0]["text"], "12.5 true")
        for value, message in [("twelve", "number"), ("yes", "boolean"), ("//evil.example", "route")]:
            source = valid.replace('amount "12.5"', f'amount "{value}"') if message == "number" else valid.replace('active "true"', f'active "{value}"') if message == "boolean" else valid.replace('target "/"', f'target "{value}"')
            with self.subTest(value=value), self.assertRaisesRegex(WebSourceError, "valid "+message):
                parse_web_source(source)


    def test_component_slots_inject_custom_content(self):
        source = """site "Slots"
    component "FeatureCard" (title: text)
        card "{{title}}"
            slot "body"
        end
    end
    page "Home" at "/"
        use "FeatureCard" title "Why PRIMORA"
            fill "body"
                heading 2 "Built for creators"
                text "Write once and reuse."
            end
        end
    end
end"""
        blocks = website_ast_to_ir(parse_web_source(source))["site"]["pages"][0]["blocks"]
        self.assertEqual(blocks[0]["title"], "Why PRIMORA")
        self.assertEqual([x["kind"] for x in blocks[0]["children"]], ["Heading", "Text"])
        self.assertEqual(blocks[0]["children"][1]["text"], "Write once and reuse.")

    def test_component_slots_reject_duplicate_and_unknown_fills(self):
        source = """site "Slots"
    component "Panel"
        slot "body"
    end
    page "Home" at "/"
        use "Panel"
            fill "body"
                text "One"
            end
            fill "body"
                text "Two"
            end
        end
    end
end"""
        with self.assertRaisesRegex(WebSourceError, "duplicate slot fill"):
            parse_web_source(source)
        with self.assertRaisesRegex(WebSourceError, "has no slot"):
            parse_web_source(source.replace('fill "body"', 'fill "missing"', 1))

    def test_slot_declarations_are_restricted_to_components(self):
        source = 'site "Slots"\\n page "Home" at "/"\\n slot "body"\\n end\\nend'
        with self.assertRaisesRegex(WebSourceError, "only be declared inside components"):
            parse_web_source(source)
