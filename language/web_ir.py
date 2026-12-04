"""PRIMORA Web Document IR v1 validation.

This validator intentionally has no third-party dependencies. It validates the
renderer-facing subset and rejects unknown fields/nodes before rendering.
"""
from __future__ import annotations

import re
from urllib.parse import urlsplit
from typing import Any


class WebIRValidationError(ValueError):
    """Invalid Web Document IR with a stable, human-readable diagnostic."""


MAX_DEPTH = 32
MAX_NODES = 10_000
SAFE_SCHEMES = {"https", "http", "mailto", "tel"}
BLOCK_FIELDS = {
    "Section": {"kind", "label", "children"},
    "Container": {"kind", "width", "children"},
    "Stack": {"kind", "direction", "gap", "children"},
    "Grid": {"kind", "minItemWidth", "gap", "children"},
    "Heading": {"kind", "level", "text"},
    "Text": {"kind", "text"},
    "Link": {"kind", "label", "to"},
    "Button": {"kind", "label", "to", "variant"},
    "Image": {"kind", "asset", "alt", "decorative", "width", "height"},
    "Card": {"kind", "title", "children"},
    "Header": {"kind", "brand", "children"},
    "Navigation": {"kind", "label", "children"},
    "Footer": {"kind", "children"},
    "Quote": {"kind", "text", "citation"}, "List": {"kind", "ordered", "items"},
    "Divider": {"kind"}, "Badge": {"kind", "label", "variant"},
}
REQUIRED = {
    "Section": {"kind", "children"}, "Container": {"kind", "children"},
    "Stack": {"kind", "direction", "children"}, "Grid": {"kind", "minItemWidth", "children"},
    "Heading": {"kind", "level", "text"}, "Text": {"kind", "text"},
    "Link": {"kind", "label", "to"}, "Button": {"kind", "label", "to"},
    "Image": {"kind", "asset", "decorative"}, "Card": {"kind", "title", "children"},
    "Header": {"kind", "brand", "children"}, "Navigation": {"kind", "label", "children"},
    "Footer": {"kind", "children"},
    "Quote": {"kind", "text"}, "List": {"kind", "items"},
    "Divider": {"kind"}, "Badge": {"kind", "label"},
}


def _fail(path: str, message: str) -> None:
    raise WebIRValidationError(f"{path}: {message}")


def _text(value: Any, path: str, minimum: int = 0, maximum: int = 10_000) -> None:
    if not isinstance(value, str) or not minimum <= len(value) <= maximum:
        _fail(path, f"expected text with length {minimum}..{maximum}")


def _safe_url(value: Any, path: str) -> None:
    _text(value, path, 1, 2048)
    if value.startswith("/") and not value.startswith("//"):
        if any(part == ".." for part in value.split("/")):
            _fail(path, "path traversal is not allowed")
        return
    parsed = urlsplit(value)
    if parsed.scheme.lower() not in SAFE_SCHEMES:
        _fail(path, "URL scheme must be http, https, mailto or tel; internal paths must start with one slash")
    if parsed.scheme.lower() in {"http", "https"} and not parsed.netloc:
        _fail(path, "absolute web URLs must include a host")


def _validate_block(block: Any, path: str, depth: int, state: dict[str, int]) -> None:
    if depth > MAX_DEPTH:
        _fail(path, f"document nesting exceeds {MAX_DEPTH}")
    state["nodes"] += 1
    if state["nodes"] > MAX_NODES:
        _fail(path, f"document exceeds {MAX_NODES} nodes")
    if not isinstance(block, dict) or not isinstance(block.get("kind"), str):
        _fail(path, "expected a block object with a kind")
    kind = block["kind"]
    if kind not in BLOCK_FIELDS:
        _fail(path, f"unknown block kind {kind!r}")
    if set(block) - BLOCK_FIELDS[kind] or REQUIRED[kind] - set(block):
        _fail(path, f"invalid fields for {kind}; allowed: {', '.join(sorted(BLOCK_FIELDS[kind]))}")
    if kind in {"Section", "Card", "Header", "Navigation", "Footer", "Container", "Stack", "Grid"}:
        children = block["children"]
        if not isinstance(children, list) or len(children) > 200:
            _fail(path + ".children", "expected an array of at most 200 blocks")
        for index, child in enumerate(children):
            _validate_block(child, f"{path}.children[{index}]", depth + 1, state)
    if kind == "Heading":
        if type(block["level"]) is not int or block["level"] not in range(1, 7):
            _fail(path + ".level", "heading level must be an integer from 1 to 6")
        _text(block["text"], path + ".text", 1, 2000)
    elif kind == "Text":
        _text(block["text"], path + ".text")
    elif kind in {"Link", "Button"}:
        _text(block["label"], path + ".label", 1, 200)
        _safe_url(block["to"], path + ".to")
        if kind == "Button" and block.get("variant", "primary") not in {"primary", "secondary", "text"}:
            _fail(path + ".variant", "unsupported button variant")
    elif kind == "Image":
        if not re.fullmatch(r"[A-Za-z0-9_-]+", str(block["asset"])):
            _fail(path + ".asset", "asset ID must contain only letters, numbers, underscore or hyphen")
        if type(block["decorative"]) is not bool:
            _fail(path + ".decorative", "must be a boolean")
        if not block["decorative"]:
            _text(block.get("alt"), path + ".alt", 1, 500)
        for dimension in ("width", "height"):
            if dimension in block and (type(block[dimension]) is not int or not 1 <= block[dimension] <= 10000):
                _fail(path + "." + dimension, "must be an integer from 1 to 10000")
    elif kind == "Grid":
        if not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?(px|rem)", block["minItemWidth"]):
            _fail(path + ".minItemWidth", "use a positive CSS length in px or rem")
    elif kind == "Stack":
        if block["direction"] not in {"vertical", "horizontal"}:
            _fail(path + ".direction", "must be vertical or horizontal")
        if "gap" in block and not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?(?:px|rem|em)", block["gap"]):
            _fail(path + ".gap", "use a numeric CSS length with px, rem or em")
    if kind == "Grid" and "gap" in block and not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?(?:px|rem|em)", block["gap"]):
        _fail(path + ".gap", "use a numeric CSS length with px, rem or em")
    elif kind == "Container" and block.get("width", "standard") not in {"narrow", "standard", "wide", "full"}:
        _fail(path + ".width", "unsupported container width")
    elif kind == "Heading":
        return
    if kind == "Quote":
        _text(block["text"], path + ".text", 1, 5000)
        if "citation" in block:
            _text(block["citation"], path + ".citation", 0, 300)
    elif kind == "List":
        if type(block.get("ordered", False)) is not bool:
            _fail(path + ".ordered", "must be a boolean")
        items = block["items"]
        if not isinstance(items, list) or not 1 <= len(items) <= 100:
            _fail(path + ".items", "expected 1..100 list items")
        for index, item in enumerate(items):
            _text(item, path + ".items[" + str(index) + "]", 1, 1000)
    elif kind == "Badge":
        _text(block["label"], path + ".label", 1, 80)
        if block.get("variant", "neutral") not in {"neutral", "success", "warning", "info"}:
            _fail(path + ".variant", "unsupported badge variant")
    if kind in {"Section", "Navigation"} and "label" in block:
        _text(block["label"], path + ".label", 1, 100)
    if kind == "Header":
        _text(block["brand"], path + ".brand", 1, 120)
    if kind == "Card":
        _text(block["title"], path + ".title", 1, 200)


def validate_web_ir(document: Any) -> dict[str, Any]:
    """Validate and return the original document without mutating it."""
    if not isinstance(document, dict) or set(document) != {"kind", "version", "site"}:
        _fail("$", "expected exactly kind, version and site")
    if document["kind"] != "WebSite" or document["version"] != "1":
        _fail("$", "expected WebSite IR version 1")
    site = document["site"]
    if not isinstance(site, dict) or set(site) != {"name", "basePath", "defaultLocale", "theme", "pages"}:
        _fail("$.site", "expected exactly name, basePath, defaultLocale, theme and pages")
    _text(site["name"], "$.site.name", 1, 120)
    _text(site["basePath"], "$.site.basePath", 1, 240)
    if not site["basePath"].startswith("/") or site["basePath"].startswith("//") or ".." in site["basePath"].split("/"):
        _fail("$.site.basePath", "must be a safe root-relative base path")
    if not re.fullmatch(r"[a-z]{2}(-[A-Z]{2})?", site["defaultLocale"]):
        _fail("$.site.defaultLocale", "invalid locale")
    if not isinstance(site["theme"], dict) or set(site["theme"]) - {"colors", "fonts", "spacing", "radius"}:
        _fail("$.site.theme", "unsupported theme token group")
    for group, values in site["theme"].items():
        if not isinstance(values, dict) or len(values) > 40:
            _fail(f"$.site.theme.{group}", "expected a token object with at most 40 entries")
        for key, value in values.items():
            if not re.fullmatch(r"[a-z][a-zA-Z0-9]*", key):
                _fail(f"$.site.theme.{group}.{key}", "invalid token name")
            _text(value, f"$.site.theme.{group}.{key}", 1, 200)
            if group == "colors" and not re.fullmatch(r"(?:#[0-9A-Fa-f]{3,8}|[A-Za-z]{1,30})", value):
                _fail(f"$.site.theme.{group}.{key}", "use a hex colour or CSS colour name")
            if group == "fonts" and not re.fullmatch(r"[A-Za-z0-9 ,_-]{1,200}", value):
                _fail(f"$.site.theme.{group}.{key}", "font stack contains unsupported characters")
            if group in {"spacing", "radius"} and not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?(?:px|rem|em|%)", value):
                _fail(f"$.site.theme.{group}.{key}", "use a numeric CSS length with px, rem, em or %")
            if any(char in value for char in ";{}<>"):
                _fail(f"$.site.theme.{group}.{key}", "unsafe token characters")
    pages = site["pages"]
    if not isinstance(pages, list) or not 1 <= len(pages) <= 100:
        _fail("$.site.pages", "expected 1..100 pages")
    routes: set[str] = set()
    state = {"nodes": 0}
    for index, page in enumerate(pages):
        path = f"$.site.pages[{index}]"
        if not isinstance(page, dict) or set(page) - {"route", "title", "description", "canonicalUrl", "blocks"} or not {"route", "title", "blocks"} <= set(page):
            _fail(path, "invalid page fields")
        route = page["route"]
        _text(route, path + ".route", 1, 240)
        if not re.fullmatch(r"/(?:[A-Za-z0-9._~/-]*)", route) or "//" in route or ".." in route.split("/"):
            _fail(path + ".route", "route must be a normalised root-relative path")
        if route in routes:
            _fail(path + ".route", "duplicate page route")
        routes.add(route)
        _text(page["title"], path + ".title", 1, 160)
        if "description" in page:
            _text(page["description"], path + ".description", 0, 320)
        if "canonicalUrl" in page:
            _safe_url(page["canonicalUrl"], path + ".canonicalUrl")
            if not page["canonicalUrl"].startswith(("https://", "http://")):
                _fail(path + ".canonicalUrl", "canonical URL must be absolute HTTP(S)")
        if not isinstance(page["blocks"], list) or len(page["blocks"]) > 500:
            _fail(path + ".blocks", "expected an array of at most 500 blocks")
        for block_index, block in enumerate(page["blocks"]):
            _validate_block(block, f"{path}.blocks[{block_index}]", 0, state)
    return document
