# PRIMORA Web Studio — Architecture and Delivery Plan

**Status:** Accepted direction; implementation proposal v0.1  
**Owner:** LX Obsidian Labs / PRIMORA  
**Principle:** Websites are authored in PRIMORA and compiled through a typed, validated document model. Web Studio is not a second programming language.

## 1. Product goal

PRIMORA must let a beginner create a polished, responsive website while still allowing an experienced developer to inspect and extend the result. The same project should support:

- visual page composition and editable PRIMORA source;
- multi-page sites with shared navigation and reusable components;
- professional typography, spacing, colour systems and themes;
- responsive layouts for mobile, tablet and desktop;
- accessible semantic HTML and keyboard interaction;
- forms, links, images, cards, galleries and calls to action;
- live preview at common viewport sizes;
- SEO metadata and social sharing metadata;
- static export that can be hosted independently;
- a future guided deployment flow, initially targeting Cloudflare Pages.

The first release is a static-site authoring and export system. It is not initially a full-stack application platform, CMS, ecommerce engine or server-side runtime.

## 2. Non-negotiable architecture

The language remains the source of truth:

~~~text
.pri source ──┐
              ├─> PRIMORA parser ─> Canonical AST v2 ─> validation
Visual editor ┘                                      |
                                                     v
                                           Web Document IR
                                                     |
                                   semantic HTML + scoped CSS
                                                     |
                                  preview / static site export
~~~

- Text editing and visual editing must produce the same canonical AST.
- The website renderer consumes validated IR, not editor-specific state.
- Visual node positions, selection and viewport state stay outside executable semantics.
- A website project must be reproducible from its source files and declared assets.
- The renderer must not evaluate arbitrary JavaScript, HTML or CSS supplied as executable code.
- Unknown nodes, attributes, URL schemes and unsupported features fail closed with diagnostics.

AST v1 is already used by the current language subset. Do not silently add website nodes to AST v1. Website constructs require a versioned AST v2 contract and an explicit migration policy.

## 3. Three platform layers

### A. PRIMORA language

Declarative website constructs describe site structure, content, navigation, design tokens, components and page metadata. Existing general-purpose statements remain available for supported program logic. The website subset should favour readable named properties over long positional argument lists.

### B. Web Document IR

A typed intermediate representation normalises the source into a predictable tree:

- Site
- Theme
- Page
- Layout
- Section
- Container
- Stack and Grid
- Header and Navigation
- Heading and Text
- Link and Button
- Image and Video
- Card and Collection
- Form and Field
- Footer
- SEO metadata

The IR is separate from the visual editor graph and is validated before rendering. It records semantic intent; it does not store arbitrary DOM fragments.

### C. Web Studio

The Studio provides:
- source editor with language-aware highlighting and diagnostics;
- component and page outline;
- visual canvas with selectable, reorderable blocks;
- properties inspector with typed controls;
- responsive viewport preview;
- theme and asset panels;
- undo/redo and autosave;
- export preview and build report.

The source editor, visual canvas and preview must remain synchronised. Invalid source must never silently preview an older AST as if it represented the current text.

## 4. Design system

Use design tokens rather than scattering visual values through generated CSS.

Token families:
- colour: brand, accent, background, surface, text, muted, border, success, warning and danger;
- typography: font families, type scale, line heights and readable measure;
- spacing: a consistent scale with responsive variants;
- shape: radius, border width and shadow/elevation;
- layout: content width, page gutters, section spacing and grid gaps;
- motion: duration, easing and reduced-motion alternatives.

Provide curated starter themes such as Editorial, Studio, Commerce, Portfolio and Minimal. Themes are starting points, not hard-coded page templates. A user can customise tokens without rewriting each component.

Modern CSS should use Grid, Flexbox, intrinsic sizing, fluid typography and container-aware adaptation where appropriate. Avoid fixed-width layouts that break on phones. Prefer CSS custom properties for tokenised design values and keep generated styles scoped to the site.

## 5. Component quality bar

Every built-in component needs:
1. a semantic HTML mapping;
2. a documented property schema and defaults;
3. responsive behaviour;
4. keyboard and screen-reader behaviour;
5. visible focus states;
6. contrast-safe theme behaviour;
7. reduced-motion behaviour where animated;
8. URL and content validation;
9. a render fixture and regression test;
10. a beginner-friendly description.

Components must not communicate meaning by colour alone. Controls must have accessible names. Images need meaningful alternative text or an explicit decorative designation. Forms need labels, validation and useful error messaging.

## 6. Visual quality bar

PRIMORA should generate deliberately designed sites, not generic blocks with random gradients. The default design system should enforce:
- a clear typographic hierarchy;
- consistent alignment and spacing;
- balanced content width and whitespace;
- intentional image ratios and crop behaviour;
- a small, coherent colour palette;
- reusable components with consistent states;
- mobile-first composition;
- no horizontal overflow at supported viewport widths.

Offer useful design presets and component variants, but keep generated output editable and standards-based.

## 7. Build and export pipeline

A build should:
1. resolve the project entry point;
2. parse every .pri source file;
3. validate AST v2 and Web Document IR;
4. validate internal page links and asset references;
5. validate metadata and accessibility requirements;
6. render semantic HTML and scoped CSS;
7. copy and fingerprint local assets;
8. emit a deterministic manifest and build report;
9. fail on errors and report warnings separately.

Initial output:
- index.html and one HTML file per route;
- generated CSS;
- copied local assets;
- sitemap.xml and robots.txt when configured;
- manifest/build report.

Static output must work on ordinary static hosting without a PRIMORA runtime installed. Do not include development editor code in production output.

## 8. Security boundaries

The initial website builder is a static renderer. It must not provide arbitrary server-side execution.

- Escape all text and attribute values.
- Validate URL schemes; allow only explicitly supported safe schemes.
- Reject script URLs and inline event-handler attributes.
- Do not allow raw script blocks in the initial language.
- Keep forms as static HTML until a separately designed, authenticated form backend exists.
- Do not expose environment variables, API keys or build secrets to browser code.
- Treat uploaded assets, imported project files and AI-generated source as untrusted.
- Enforce source, asset, nesting and output-size limits.
- Do not mistake AST validation for an operating-system sandbox.

## 9. Performance and search quality

Generated sites should be lightweight by default:
- semantic content present in HTML;
- minimal JavaScript and no client framework requirement for static pages;
- responsive images with width/height and lazy loading where appropriate;
- fonts loaded efficiently with sensible fallbacks;
- CSS split or scoped by page where it measurably helps;
- avoid layout shift by reserving media dimensions;
- page titles, descriptions, canonical URLs and social metadata;
- sitemap and robots configuration;
- descriptive links and headings.

Use Core Web Vitals and accessibility audits as measurable quality gates rather than claiming a site is fast or accessible because it looks correct in one preview.

## 10. Delivery milestones

### W1 — Language and IR contract
- define AST v2 website node schema;
- define Web Document IR v1;
- define route, asset, theme and metadata rules;
- document migration and failure behaviour.

### W2 — Static renderer
- render validated IR to semantic HTML;
- generate scoped CSS from tokens and component schemas;
- add safe escaping and URL validation;
- build a deterministic CLI command.

### W3 — Starter components and themes
- header/navigation, hero, section, grid, card, image, CTA, form shell and footer;
- Editorial, Studio, Commerce, Portfolio and Minimal themes;
- component fixtures and responsive tests.

### W4 — Browser preview
- multi-page route preview;
- viewport switching;
- source diagnostics;
- asset panel and page outline.

### W5 — Visual editing
- AST-to-graph projection and graph-to-AST serialization;
- selection, property editing, reordering, undo/redo;
- round-trip conformance tests.

### W6 — Export and deployment
- deterministic static export;
- link and asset checks;
- deployment adapter for Cloudflare Pages;
- deployment preview and explicit user confirmation before publishing.

## 11. Acceptance criteria for the first usable release

A user can create a multi-page portfolio or small business website, preview it at mobile/tablet/desktop widths, edit content and theme tokens, run a build, and export a static site. The exported site must not require PRIMORA or a JavaScript framework to display its core content.

No milestone is complete solely because a design document exists. Each implementation milestone requires source changes, automated tests, visual fixtures and a passing CI run.
