// PRIMORA Web Document IR v1 validator. Kept behaviourally aligned with language/web_ir.py.
export class WebIRValidationError extends Error {}

const SAFE_SCHEMES = new Set(["https:", "http:", "mailto:", "tel:"]);
const FIELDS = {
  Section: ["kind", "label", "children"], Container: ["kind", "width", "children"],
  Stack: ["kind", "direction", "gap", "children"], Grid: ["kind", "minItemWidth", "gap", "children"],
  Heading: ["kind", "level", "text"], Text: ["kind", "text"],
  Link: ["kind", "label", "to"], Button: ["kind", "label", "to", "variant"],
  Image: ["kind", "asset", "alt", "decorative", "width", "height"],
  Card: ["kind", "title", "children"], Header: ["kind", "brand", "children"],
  Navigation: ["kind", "label", "children"], Footer: ["kind", "children"],
  Quote: ["kind", "text"], List: ["kind", "items"], Divider: ["kind"], Badge: ["kind", "label"],
  Quote: ["kind", "text", "citation"], List: ["kind", "ordered", "items"], Divider: ["kind"], Badge: ["kind", "label", "variant"],
};
const REQUIRED = {
  Section: ["kind", "children"], Container: ["kind", "children"],
  Stack: ["kind", "direction", "children"], Grid: ["kind", "minItemWidth", "children"],
  Heading: ["kind", "level", "text"], Text: ["kind", "text"],
  Link: ["kind", "label", "to"], Button: ["kind", "label", "to"],
  Image: ["kind", "asset", "decorative"], Card: ["kind", "title", "children"],
  Header: ["kind", "brand", "children"], Navigation: ["kind", "label", "children"],
  Footer: ["kind", "children"],
};
const fail = (path, message) => { throw new WebIRValidationError(path + ": " + message); };
function text(value, path, min = 0, max = 10000) {
  if (typeof value !== "string" || value.length < min || value.length > max)
    fail(path, "expected text with length " + min + ".." + max);
}
function safeUrl(value, path) {
  text(value, path, 1, 2048);
  if (value.startsWith("/") && !value.startsWith("//")) {
    if (value.split("/").includes("..")) fail(path, "path traversal is not allowed");
    return;
  }
  let parsed;
  try { parsed = new URL(value); } catch { fail(path, "invalid URL"); }
  if (!SAFE_SCHEMES.has(parsed.protocol)) fail(path, "URL scheme must be http, https, mailto or tel; internal paths must start with one slash");
  if (["http:", "https:"].includes(parsed.protocol) && !parsed.hostname) fail(path, "absolute web URLs must include a host");
}
function validateBlock(block, path, depth, state) {
  if (depth > 32) fail(path, "document nesting exceeds 32");
  if (++state.nodes > 10000) fail(path, "document exceeds 10000 nodes");
  if (!block || typeof block !== "object" || Array.isArray(block) || typeof block.kind !== "string")
    fail(path, "expected a block object with a kind");
  const kind = block.kind, fields = FIELDS[kind];
  if (!fields) fail(path, "unknown block kind " + JSON.stringify(kind));
  if (Object.keys(block).some(key => !fields.includes(key)) || REQUIRED[kind].some(key => !Object.hasOwn(block, key)))
    fail(path, "invalid fields for " + kind + "; allowed: " + fields.join(", "));
  if (["Section", "Card", "Header", "Navigation", "Footer", "Container", "Stack", "Grid"].includes(kind)) {
    if (!Array.isArray(block.children) || block.children.length > 200) fail(path + ".children", "expected an array of at most 200 blocks");
    block.children.forEach((child, i) => validateBlock(child, path + ".children[" + i + "]", depth + 1, state));
  }
  if (kind === "Heading") {
    if (!Number.isInteger(block.level) || block.level < 1 || block.level > 6) fail(path + ".level", "heading level must be an integer from 1 to 6");
    text(block.text, path + ".text", 1, 2000);
  } else if (kind === "Text") text(block.text, path + ".text");
  else if (kind === "Link" || kind === "Button") {
    text(block.label, path + ".label", 1, 200); safeUrl(block.to, path + ".to");
    if (kind === "Button" && !["primary", "secondary", "text"].includes(block.variant ?? "primary")) fail(path + ".variant", "unsupported button variant");
  } else if (kind === "Image") {
    if (typeof block.asset !== "string" || !/^[A-Za-z0-9_-]+$/.test(block.asset)) fail(path + ".asset", "invalid asset ID");
    if (typeof block.decorative !== "boolean") fail(path + ".decorative", "must be a boolean");
    if (!block.decorative) text(block.alt, path + ".alt", 1, 500);
    for (const dimension of ["width", "height"]) if (dimension in block && (!Number.isInteger(block[dimension]) || block[dimension] < 1 || block[dimension] > 10000)) fail(path + "." + dimension, "must be an integer from 1 to 10000");
  } else if (kind === "Grid" && !/^[0-9]+(?:\.[0-9]+)?(px|rem)$/.test(block.minItemWidth)) fail(path + ".minItemWidth", "use a CSS length in px or rem");
  else if (kind === "Stack" && !["vertical", "horizontal"].includes(block.direction)) fail(path + ".direction", "must be vertical or horizontal");
  if (["Stack", "Grid"].includes(kind) && "gap" in block && !/^[0-9]+(?:\.[0-9]+)?(?:px|rem|em)$/.test(block.gap)) fail(path + ".gap", "use a numeric CSS length with px, rem or em");
  else if (kind === "Container" && !["narrow", "standard", "wide", "full"].includes(block.width ?? "standard")) fail(path + ".width", "unsupported container width");
  if (kind === "Quote") { text(block.text, path + ".text", 1, 5000); if ("citation" in block) text(block.citation, path + ".citation", 0, 300); }
  else if (kind === "List") {
    if ("ordered" in block && typeof block.ordered !== "boolean") fail(path + ".ordered", "must be a boolean");
    if (!Array.isArray(block.items) || block.items.length < 1 || block.items.length > 100) fail(path + ".items", "expected 1..100 list items");
    block.items.forEach((item, i) => text(item, path + ".items[" + i + "]", 1, 1000));
  } else if (kind === "Badge") {
    text(block.label, path + ".label", 1, 80);
    if (!["neutral", "success", "warning", "info"].includes(block.variant ?? "neutral")) fail(path + ".variant", "unsupported badge variant");
  }
  if (["Section", "Navigation"].includes(kind) && "label" in block) text(block.label, path + ".label", 1, 100);
  if (kind === "Header") text(block.brand, path + ".brand", 1, 120);
  if (kind === "Card") text(block.title, path + ".title", 1, 200);
}
export function validateWebIR(document) {
  if (!document || typeof document !== "object" || Array.isArray(document) ||
      Object.keys(document).sort().join(",") !== "kind,site,version" ||
      document.kind !== "WebSite" || document.version !== "1")
    fail("$", "expected WebSite IR v1 with exactly kind, version and site");
  const site = document.site;
  if (!site || typeof site !== "object" || Array.isArray(site) ||
      Object.keys(site).sort().join(",") !== "basePath,defaultLocale,name,pages,theme")
    fail("$.site", "expected exactly name, basePath, defaultLocale, theme and pages");
  text(site.name, "$.site.name", 1, 120); text(site.basePath, "$.site.basePath", 1, 240);
  if (!site.basePath.startsWith("/") || site.basePath.startsWith("//") || site.basePath.split("/").includes("..")) fail("$.site.basePath", "must be a safe root-relative base path");
  if (typeof site.defaultLocale !== "string" || !/^[a-z]{2}(-[A-Z]{2})?$/.test(site.defaultLocale)) fail("$.site.defaultLocale", "invalid locale");
  if (!site.theme || typeof site.theme !== "object" || Array.isArray(site.theme) || Object.keys(site.theme).some(k => !["colors", "fonts", "spacing", "radius"].includes(k))) fail("$.site.theme", "unsupported theme token group");
  for (const [group, values] of Object.entries(site.theme)) {
    if (!values || typeof values !== "object" || Array.isArray(values) || Object.keys(values).length > 40) fail("$.site.theme." + group, "expected token object with at most 40 entries");
    for (const [key, value] of Object.entries(values)) {
      if (!/^[a-z][a-zA-Z0-9]*$/.test(key)) fail("$.site.theme." + group + "." + key, "invalid token name");
      text(value, "$.site.theme." + group + "." + key, 1, 200);
      if (group === "colors" && !/^(?:#[0-9A-Fa-f]{3,8}|[A-Za-z]{1,30})$/.test(value)) fail("$.site.theme." + group + "." + key, "use a hex colour or CSS colour name");
      if (group === "fonts" && !/^[A-Za-z0-9 ,_-]{1,200}$/.test(value)) fail("$.site.theme." + group + "." + key, "font stack contains unsupported characters");
      if (["spacing", "radius"].includes(group) && !/^[0-9]+(?:\.[0-9]+)?(?:px|rem|em|%)$/.test(value)) fail("$.site.theme." + group + "." + key, "use a numeric CSS length with px, rem, em or %");
      if (/[;{}<>]/.test(value)) fail("$.site.theme." + group + "." + key, "unsafe token characters");
    }
  }
  if (!Array.isArray(site.pages) || site.pages.length < 1 || site.pages.length > 100) fail("$.site.pages", "expected 1..100 pages");
  const routes = new Set(), state = { nodes: 0 };
  site.pages.forEach((page, index) => {
    const path = "$.site.pages[" + index + "]";
    if (!page || typeof page !== "object" || Array.isArray(page) ||
        Object.keys(page).some(k => !["route", "title", "description", "canonicalUrl", "blocks"].includes(k)) ||
        !["route", "title", "blocks"].every(k => Object.hasOwn(page, k))) fail(path, "invalid page fields");
    text(page.route, path + ".route", 1, 240);
    if (!/^\/(?:[A-Za-z0-9._~/-]*)$/.test(page.route) || page.route.includes("//") || page.route.split("/").includes("..")) fail(path + ".route", "route must be a normalised root-relative path");
    if (routes.has(page.route)) fail(path + ".route", "duplicate page route");
    routes.add(page.route); text(page.title, path + ".title", 1, 160);
    if ("description" in page) text(page.description, path + ".description", 0, 320);
    if ("canonicalUrl" in page) {
      safeUrl(page.canonicalUrl, path + ".canonicalUrl");
      if (!/^https?:\/\//.test(page.canonicalUrl)) fail(path + ".canonicalUrl", "canonical URL must be absolute HTTP(S)");
    }
    if (!Array.isArray(page.blocks) || page.blocks.length > 500) fail(path + ".blocks", "expected an array of at most 500 blocks");
    page.blocks.forEach((block, i) => validateBlock(block, path + ".blocks[" + i + "]", 0, state));
  });
  return document;
}
