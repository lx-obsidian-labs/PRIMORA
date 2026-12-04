# PRIMORA Web Studio — Implementation Status

**Status date:** 2026-12-04  
**Track:** Web Studio W1 foundation and W2 renderer prototype

## Implemented in the repository

- Machine-readable Web Document IR v1 schema: schemas/web-document-ir-v1.schema.json.
- Python validator: language/web_ir.py.
- JavaScript validator: web/web-ir.mjs.
- Shared multi-page fixture: tests/fixtures/web-site-v1.json.
- Python static renderer: language/web_renderer.py.
- pri build-web command for building a validated Web Document IR JSON file.
- Tests for unknown node rejection, unsafe URL schemes, duplicate routes, image alternative text, CSS token injection, route resolution, asset traversal, escaping, multi-page output, and rich content nodes (Quote, List, Divider, Badge).
- CI runs the Python test suite and JavaScript Web IR conformance tests.

## Current build command

The first renderer accepts typed Web Document IR as JSON. This is a deliberate transitional interface: the website-specific .pri grammar and AST v2 parser have not yet been implemented.

~~~bash
pri build-web project.web.json --out dist \
  --assets-dir public-assets \
  --asset-manifest assets.json
~~~

The asset manifest maps stable logical IDs to paths relative to the asset directory:

~~~json
{
  "brand-mark": "images/brand-mark.webp",
  "studio-hero": "images/studio-hero.webp"
}
~~~

The renderer currently emits static HTML, CSS, a sitemap, robots.txt and a deterministic build manifest. It copies only supported raster image formats and hashes copied asset filenames. Internal links must resolve to declared pages. Arbitrary scripts, raw HTML, inline event handlers and server-side execution are not supported.

## Current limitations

- The website authoring grammar is not yet available in .pri; JSON IR is the temporary input.
- Python is the authoritative static renderer. The browser runtime currently validates the same IR but does not independently render/export it.
- No visual editor, live canvas, drag-and-drop, undo/redo, asset manager UI or Cloudflare deployment adapter exists yet.
- Forms are not included in the first renderer subset.\n- Rich content includes Quote, ordered/unordered List, Divider and styled Badge nodes. These are content primitives, not interactive widgets.
- Browser-level accessibility, responsive visual regression and performance audits remain outstanding.
- The JSON Schema and the hand-written validators must continue to be checked against the same positive and negative fixtures. CI passing is required before treating a change as conformant.

## Next implementation sequence

1. Finish and verify the renderer/CLI CI run.
2. Define website syntax and AST v2 nodes without modifying AST v1.
3. Implement Python and JavaScript parsers that emit the same AST v2 structure.
4. Lower AST v2 website nodes into Web Document IR v1.
5. Add .pri project build support and starter site templates.
6. Add preview, visual editing and export UX only after source/IR parity is established.
