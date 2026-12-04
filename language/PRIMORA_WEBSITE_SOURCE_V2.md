# PRIMORA Website Source v2 — Initial Declarative Grammar

Status: implemented initial subset; AST v2 is separate from executable AST v1. Python and JavaScript parsers are intended to emit the same JSON-compatible `WebsiteProgram` tree. The website compiler lowers that tree into Web Document IR v1, validates the IR, then uses the existing static renderer.

## 1. First native website program

```pri
site "SOLE DISTRICT"
    theme "streetwear"
        color primary "#D6FF3F"
    end

    page "Home" at "/"
        header "SOLE DISTRICT"
            nav "Main navigation"
                link "Home" to "/"
                link "Shop" to "/shop"
            end
        end

        section "Hero"
            container wide
                heading 1 "MAKE EVERY STEP COUNT."
                text "Fresh silhouettes. Everyday comfort."
                button "Shop now" to "/shop"
            end
        end

        footer
            text "SOLE DISTRICT. Find your pace."
        end
    end
end
```

Build it with:

```bash
pri build-web examples/shoe-store/sole-district.pri --out dist
```

## 2. Supported statements

- `site "Name"` — opens the one required root block.
- `theme "streetwear|minimal|studio"` — selects a built-in design-token preset.
- `color token "#RRGGBB"` — overrides a colour token inside a theme.
- `page "Title" at "/route"` — declares a page and its route.
- `description "Summary"` — sets the page's search-result description (optional; first text block remains the fallback).
- `canonical "https://example.com/route"` — sets an absolute canonical URL (optional).
- `header "Brand"`, `nav ["Accessible label"]`, `footer` — site chrome.
- `section "Label"`, `container [narrow|standard|wide|full]`, `grid [min 16rem]`, `card "Title"` — layout and grouping.
- `heading 1..6 "Text"`, `text "Text"`, `link "Label" to "/route"`, `button "Label" to "/route" [primary|secondary|text]`.
- `image asset_id alt "Description"` — references a logical image asset ID.

Each block is closed with `end`. Indentation is for readability; block structure is determined by `end`. Strings use JSON-compatible double-quoted escaping. Comments occupy a full line beginning with `#`.

## 3. AST v2 contract

The parser emits:

```json
{
  "kind": "WebsiteProgram",
  "version": "2",
  "body": {
    "kind": "Site",
    "name": "SOLE DISTRICT",
    "children": []
  }
}
```

Nested nodes use explicit `kind` fields and child arrays. Source line metadata is diagnostic-only and is removed during lowering. Theme declarations contain a selected preset and resolved token groups. The lowering function converts this website AST into Web Document IR v1; the existing renderer does not consume AST v2 directly.

## 4. Compatibility boundary

- Executable language AST v1 remains unchanged.
- Website AST v2 is a separate top-level program kind; it is not accepted by the v1 expression runtime.
- Web Document IR remains its own independently versioned renderer contract.
- The CLI selects the website parser for `.pri` input to `pri build-web`; JSON input continues to be treated as Web Document IR.
- Unknown or misplaced statements fail with a source line diagnostic.
- Python and JavaScript implementations must pass the same source fixture and equivalent IR checks.

## 5. Deliberate limitations in this first slice

This is not yet the complete website language. It does not implement variables, reusable user-defined components, product databases, shopping cart, checkout, payment processing, server-side forms, CMS, animation timelines, arbitrary CSS/HTML/JavaScript, or the visual drag-and-drop editor. Product content and prices in the example are demonstration copy. Image references require an asset manifest at build time.

## 6. Conformance gate

A release must run Python unit tests, JavaScript parser tests, shared source fixtures, Web IR validation, renderer tests, and CLI smoke tests. Do not declare Python/JavaScript parity complete based on a single happy-path example; expand the shared corpus with malformed nesting, unsafe routes, escaped strings, unknown statements, duplicate routes, invalid theme tokens, and maximum-depth cases.
