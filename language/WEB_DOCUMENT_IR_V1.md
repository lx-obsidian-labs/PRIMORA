# PRIMORA Web Document IR v1

**Status:** Proposed normative contract for the Web Studio implementation.  
**Compatibility:** Separate from executable AST v1. Website syntax must be introduced through a versioned AST v2; this document does not authorise changing AST v1 in place.

## 1. Purpose

Web Document IR is the typed, renderer-facing representation of a PRIMORA website. It describes semantic content and layout intent. It is not raw HTML, CSS, JavaScript, a DOM snapshot or visual-editor state.

The IR is deterministic JSON. The same validated IR must render to equivalent output in every supported build environment.

## 2. Envelope

~~~json
{
  "kind": "WebSite",
  "version": "1",
  "site": {
    "name": "Northstar Studio",
    "basePath": "/",
    "defaultLocale": "en",
    "theme": {},
    "pages": []
  }
}
~~~

The envelope is illustrative. A production schema must specify required fields, limits and exact node contracts before renderer implementation.

## 3. Core node families

### Site
Owns site identity, base path, default locale, theme and ordered pages.

### Theme
Owns named design tokens. Initial token groups: colour, typography, spacing, shape, elevation, content width and motion. Tokens are validated values, not arbitrary CSS declarations.

### Page
Owns a unique route, title, description, optional canonical URL, social image reference and ordered root blocks. Routes must be normalised and unique.

### Layout
- Container: readable content width and page gutters.
- Stack: vertical or horizontal flow with a tokenised gap.
- Grid: responsive columns, minimum item width and tokenised gap.
- Section: semantic page region with optional landmark label.

### Content
- Heading: level 1–6 and text.
- Text: plain text content and supported emphasis marks.
- Link: safe destination and accessible label.
- Button: a semantic link or a form control; its role must be explicit.
- Image: asset reference, alternative text, decorative flag and crop intent.
- Video: local or allow-listed media reference with accessible fallback.

### Components
- Header and Navigation;
- Card and Collection;
- CallToAction;
- Form and Field;
- Footer.

Components are composed from the same typed primitives. They do not introduce a separate execution model.

## 4. Layout semantics

The IR records intent, not pixel coordinates. For example, a responsive grid describes minimum item width and gap tokens rather than hard-coded positions. The renderer chooses CSS Grid/Flexbox and fluid constraints.

Absolute positioning is not a default layout primitive. It may be added later for decorative layers with explicit overflow and responsive rules.

## 5. Asset references

Assets are addressed by project-relative logical IDs, never arbitrary machine paths. The project manifest records each asset's path, media type, size and content digest. The renderer rejects path traversal, unsupported media types and unresolved references.

Image nodes must provide either meaningful alternative text or an explicit decorative designation. Generated markup reserves intrinsic dimensions to reduce layout shift.

## 6. Routes and navigation

- Every page has one unique normalised route.
- Internal links resolve against the site route table.
- External links require an explicit safe URL scheme.
- javascript:, data: and other executable URL schemes are rejected.
- The renderer must not infer routes from labels.
- Missing internal destinations are build errors.

## 7. Accessibility invariants

- A page has a meaningful title and a coherent heading outline.
- Interactive controls have accessible names.
- Navigation landmarks are labelled when there are multiple navigation regions.
- Keyboard focus is visible and not obscured.
- Form controls have labels and error descriptions.
- Images have alt text or are explicitly decorative.
- Motion has a reduced-motion alternative.
- Colour is not the sole carrier of state or meaning.

Some checks are statically enforceable; others require browser-based audits and human review. The build report must distinguish these categories.

## 8. Rendering contract

The renderer:
1. accepts only validated Web Document IR;
2. emits semantic HTML;
3. escapes text and attribute values;
4. emits scoped CSS generated from validated theme tokens and component schemas;
5. does not execute source content;
6. does not emit arbitrary inline scripts or event-handler attributes;
7. emits stable, deterministic output for identical inputs and renderer version;
8. reports warnings and errors with source spans when available.

The initial target is static HTML and CSS. Interactivity should use native HTML elements and small, explicitly reviewed runtime modules. Arbitrary JavaScript authoring is deferred.

## 9. Resource limits

The implementation must define and test limits for:
- pages per site;
- blocks per page;
- tree depth;
- text and attribute lengths;
- asset count and total asset bytes;
- CSS output bytes;
- generated HTML bytes;
- URL length.

Limits must be configurable within safe platform ceilings and produce stable diagnostics.

## 10. Versioning

The IR version is independent of the language and AST version. Breaking changes require an IR version increment and migration guidance. Unknown required node kinds or fields fail closed. Optional metadata may be ignored only when explicitly designated non-semantic.

## 11. Conformance requirements

Before declaring IR v1 implemented:
- publish a machine-readable JSON Schema;
- validate positive and negative fixtures in Python and JavaScript;
- verify route and asset resolution;
- test escaping and unsafe URL rejection;
- compare deterministic render output;
- run accessibility checks on representative pages;
- test mobile, tablet and desktop viewport fixtures;
- test visual-editor graph-to-IR and IR-to-graph round trips once visual editing exists.

This document defines a proposed contract, not an implemented renderer.
