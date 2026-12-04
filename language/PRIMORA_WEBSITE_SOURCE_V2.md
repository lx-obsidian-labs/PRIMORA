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
- `component "Name" (property_a, property_b)` — defines a reusable, parameterized block at site scope. Properties default to `text`; explicit types are `text`, `number`, `boolean` and `route`, e.g. `(title: text, price: number, featured: boolean, target: route)`.
- `use "Name" property_a "value"` — inserts a component instance wherever website content is allowed, including inside another component. Add `fill "slot_name"` blocks to supply custom content; close the component use with `end`. A parent component can interpolate its own properties into a nested component invocation.
- `description "Summary"` — sets the page's search-result description (optional; first text block remains the fallback).
- `canonical "https://example.com/route"` — sets an absolute canonical URL (optional).
- `header "Brand"`, `nav ["Accessible label"]`, `footer` — site chrome. Components can contain these blocks, sections, containers, grids, cards, text, headings, images and links.
- `slot "content"` declares a named insertion point inside a component. A matching `fill "content"` block supplies normal PRIMORA website content at the call site. Unfilled slots expand to empty content. Slot names must be unique per component, and fills must match declared slots.
- Component values interpolate declared properties using `{{property_name}}`. Invocation values remain quoted strings; typed values are validated before expansion. Numbers must use finite decimal notation, booleans must be `true` or `false`, and routes must start with exactly one slash.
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

This is not yet the complete website language. Reusable components are currently static templates with required typed properties; defaults, component imports and shared component libraries are not implemented. Nested components are expanded recursively with a 16-level expansion limit and runtime cycle guard. It also does not implement product databases, shopping cart, checkout, payment processing, server-side forms, CMS, animation timelines, arbitrary CSS/HTML/JavaScript, or the visual drag-and-drop editor. Product content and prices in the example are demonstration copy. Image references require an asset manifest at build time.

## 6. Component model and current constraints

- Component definitions are declared directly inside `site` and are not rendered as pages.
- Component instances are allowed in page content and supported component-content containers, including inside component templates.
- Names are unique per site; parameters are unique identifiers, with a maximum of 20 per component.
- Every invocation must supply the exact declared property set; missing, extra and duplicate properties are rejected.
- Interpolation uses `{{property_name}}` in string values. A reference to an undeclared property fails during lowering.
- Values are quoted strings up to 1,000 characters and checked against their declared type. Route properties are checked against declared pages after component expansion. Values remain subject to normal Web IR validation and HTML escaping at render time.
- Component expansion is capped at 16 levels. Component-to-component nesting is not yet exposed by the grammar.

## 7. Conformance gate

A release must run Python unit tests, JavaScript parser tests, shared source fixtures (including component declarations and instances), Web IR validation, renderer tests, and CLI smoke tests. Do not declare Python/JavaScript parity complete based on a single happy-path example; expand the shared corpus with malformed nesting, unsafe routes, escaped strings, unknown statements, duplicate routes, invalid theme tokens, and maximum-depth cases.
