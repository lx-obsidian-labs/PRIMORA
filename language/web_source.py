"""Native PRIMORA website source parser and AST v2 -> Web Document IR v1 lowering.

This deliberately supports a small, explicit declarative subset. It does not
change or reinterpret executable AST v1 programs.
"""
from __future__ import annotations

import json
import re
from typing import Any


class WebSourceError(ValueError):
    """Source-located website syntax error."""


_STRING = r'"(?:\\.|[^"\\])*"'
_ROUTE = r'"/(?:[^"\\]|\\.)*"'
_IDENT = r'[A-Za-z][A-Za-z0-9]*'
_PRESETS = {
    "streetwear": {
        "colors": {"primary": "#D6FF3F", "background": "#10110E", "surface": "#1B1D18", "text": "#F5F5EF", "muted": "#B4B8AA", "border": "#34382D"},
        "fonts": {"body": "Arial, sans-serif", "heading": "Arial, sans-serif"},
        "spacing": {"section": "5rem"}, "radius": {"card": "1.25rem"},
    },
    "minimal": {
        "colors": {"primary": "#222222", "background": "#FFFFFF", "surface": "#F5F5F5", "text": "#171717", "muted": "#666666", "border": "#DDDDDD"},
        "fonts": {"body": "Arial, sans-serif", "heading": "Arial, sans-serif"},
        "spacing": {"section": "4rem"}, "radius": {"card": "0.5rem"},
    },
    "studio": {
        "colors": {"primary": "#2E6BFF", "background": "#0B0B0F", "surface": "#171923", "text": "#F7F8FA", "muted": "#A7ADBA", "border": "#303544"},
        "fonts": {"body": "Arial, sans-serif", "heading": "Arial, sans-serif"},
        "spacing": {"section": "5rem"}, "radius": {"card": "1rem"},
    },
}


def _string(raw: str, line: int) -> str:
    try:
        value = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise WebSourceError(f"Line {line}, column {exc.colno}: invalid quoted string.") from None
    if not isinstance(value, str):
        raise WebSourceError(f"Line {line}: expected quoted text.")
    return value


def parse_web_source(source: str) -> dict[str, Any]:
    """Parse the v2 declarative website subset into a versioned AST."""
    if not isinstance(source, str):
        raise TypeError("PRIMORA website source must be text.")
    if len(source) > 50_000:
        raise WebSourceError("Website source exceeds the 50,000-character limit.")
    lines = [(i, raw.strip()) for i, raw in enumerate(source.splitlines(), 1)
             if raw.strip() and not raw.lstrip().startswith("#")]
    if not lines or not lines[0][1].startswith("site "):
        raise WebSourceError("Line 1: a website project must begin with site \"Your brand\".")
    index = 0

    def block(stops: set[str], depth: int, context: str) -> list[dict[str, Any]]:
        nonlocal index
        if depth > 24:
            raise WebSourceError("Website blocks are nested too deeply (24 limit).")
        result: list[dict[str, Any]] = []
        while index < len(lines):
            line_no, text = lines[index]
            word = text.split(None, 1)[0].lower()
            if word in stops:
                break
            index += 1
            if word in {"site", "theme", "page", "component", "section", "container", "grid", "card", "header", "nav", "footer"}:
                if word == "site" and depth == 0:
                    m = re.fullmatch(rf'site\s+({_STRING})', text)
                    if not m: raise WebSourceError(f"Line {line_no}: write site \"Brand name\".")
                    result.append({"kind": "Site", "name": _string(m.group(1), line_no), "children": block({"end"}, depth + 1, "site")})
                elif word == "theme" and context == "site":
                    m = re.fullmatch(rf'theme\s+({_STRING})', text)
                    if not m: raise WebSourceError(f"Line {line_no}: write theme \"streetwear\".")
                    preset = _string(m.group(1), line_no).lower()
                    if preset not in _PRESETS: raise WebSourceError(f"Line {line_no}: unknown theme {preset!r}; choose streetwear, minimal or studio.")
                    colors = dict(_PRESETS[preset]["colors"])
                    theme_children = block({"end"}, depth + 1, "theme")
                    for child in theme_children:
                        if child["kind"] != "Color": raise WebSourceError(f"Line {child['line']}: only color tokens are allowed inside theme.")
                        colors[child["name"]] = child["value"]
                    result.append({"kind": "Theme", "preset": preset, "tokens": {**_PRESETS[preset], "colors": colors}})
                elif word == "component" and context == "site":
                    m = re.fullmatch(rf'component\s+({_STRING})(?:\s*\(([^)]*)\))?', text, re.I)
                    if not m: raise WebSourceError(f"Line {line_no}: write component SiteHeader (brand, shop_route).")
                    name = _string(m.group(1), line_no)
                    raw_params = [part.strip() for part in (m.group(2) or "").split(",") if part.strip()]
                    params = []
                    for part in raw_params:
                        bits = [x.strip() for x in part.split(":")]
                        if len(bits) not in {1, 2}: raise WebSourceError(f"Line {line_no}: property syntax is name or name: text|number|boolean|route.")
                        ptype = bits[1].lower() if len(bits) == 2 else "text"
                        if ptype not in {"text", "number", "boolean", "route"}: raise WebSourceError(f"Line {line_no}: unknown property type {ptype!r}.")
                        params.append({"name": bits[0], "type": ptype})
                    pnames = [p["name"] for p in params]
                    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,63}", name) or len(params) > 20 or any(not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", p) for p in pnames) or len(set(pnames)) != len(pnames):
                        raise WebSourceError(f"Line {line_no}: component name or parameter list is invalid.")
                    result.append({"kind": "ComponentDefinition", "name": name, "parameters": params, "children": block({"end"}, depth + 1, "component")})
                elif word == "page" and context == "site":
                    m = re.fullmatch(rf'page\s+({_STRING})\s+at\s+({_ROUTE})', text, re.I)
                    if not m: raise WebSourceError(f"Line {line_no}: write page \"Home\" at \"/\".")
                    result.append({"kind": "Page", "title": _string(m.group(1), line_no), "route": _string(m.group(2), line_no), "children": block({"end"}, depth + 1, "page")})
                elif word == "section" and context in {"page", "section", "component", "slot_fill"}:
                    m = re.fullmatch(rf'section\s+({_STRING})', text)
                    if not m: raise WebSourceError(f"Line {line_no}: write section \"Hero\".")
                    result.append({"kind": "Section", "label": _string(m.group(1), line_no), "children": block({"end"}, depth + 1, "section")})
                elif word == "container" and context in {"page", "section", "card", "component", "slot_fill"}:
                    m = re.fullmatch(r'container(?:\s+(narrow|standard|wide|full))?', text, re.I)
                    if not m: raise WebSourceError(f"Line {line_no}: use container, container wide, narrow, standard or full.")
                    result.append({"kind": "Container", "width": (m.group(1) or "standard").lower(), "children": block({"end"}, depth + 1, "container")})
                elif word == "grid" and context in {"page", "section", "container", "component", "slot_fill"}:
                    m = re.fullmatch(r'grid(?:\s+min\s+([0-9]+(?:\.[0-9]+)?(?:px|rem)))?', text, re.I)
                    if not m: raise WebSourceError(f"Line {line_no}: write grid or grid min 16rem.")
                    result.append({"kind": "Grid", "minItemWidth": m.group(1) or "16rem", "gap": "1.25rem", "children": block({"end"}, depth + 1, "grid")})
                elif word == "card" and context in {"grid", "section", "container", "component", "slot_fill"}:
                    m = re.fullmatch(rf'card\s+({_STRING})', text)
                    if not m: raise WebSourceError(f"Line {line_no}: write card \"Product name\".")
                    result.append({"kind": "Card", "title": _string(m.group(1), line_no), "children": block({"end"}, depth + 1, "card")})
                elif word == "header" and context in {"page", "component", "slot_fill"}:
                    m = re.fullmatch(rf'header\s+({_STRING})', text)
                    if not m: raise WebSourceError(f"Line {line_no}: write header \"Brand name\".")
                    result.append({"kind": "Header", "brand": _string(m.group(1), line_no), "children": block({"end"}, depth + 1, "header")})
                elif word == "nav" and context == "header":
                    m = re.fullmatch(rf'nav(?:\s+({_STRING}))?', text)
                    if not m: raise WebSourceError(f"Line {line_no}: write nav or nav \"Main navigation\".")
                    result.append({"kind": "Navigation", "label": _string(m.group(1), line_no) if m.group(1) else "Main navigation", "children": block({"end"}, depth + 1, "nav")})
                elif word == "footer" and context in {"page", "component", "slot_fill"}:
                    if text.lower() != "footer": raise WebSourceError(f"Line {line_no}: write footer.")
                    result.append({"kind": "Footer", "children": block({"end"}, depth + 1, "footer")})
                else:
                    raise WebSourceError(f"Line {line_no}: '{word}' is not allowed inside {context}.")
                if index >= len(lines) or lines[index][1].lower() != "end":
                    raise WebSourceError(f"Line {line_no}: this '{word}' block needs 'end'.")
                index += 1
                result[-1]["line"] = line_no
                continue
            if word == "slot" and context in {"page", "component", "section", "container", "grid", "card"}:
                m = re.fullmatch(rf'slot\s+({_STRING})', text, re.I)
                if not m: raise WebSourceError(f"Line {line_no}: write slot \"content\".")
                slot_name = _string(m.group(1), line_no)
                if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,63}", slot_name): raise WebSourceError(f"Line {line_no}: slot names must be simple identifiers.")
                result.append({"kind": "ComponentSlot", "name": slot_name, "line": line_no})
                continue
            if word == "fill" and context == "component_use":
                m = re.fullmatch(rf'fill\s+({_STRING})', text, re.I)
                if not m: raise WebSourceError(f"Line {line_no}: write fill \"content\".")
                fill_name = _string(m.group(1), line_no)
                children = block({"end"}, depth + 1, "slot_fill")
                if index >= len(lines) or lines[index][1].lower() != "end": raise WebSourceError(f"Line {line_no}: fill block needs 'end'.")
                index += 1
                result.append({"kind": "ComponentFill", "name": fill_name, "children": children, "line": line_no})
                continue
            if word == "use" and context in {"page", "component", "slot_fill", "section", "container", "grid", "card"}:
                m = re.match(rf'use\s+({_STRING})', text, re.I)
                if not m: raise WebSourceError(f"Line {line_no}: write use ComponentName property value.")
                name = _string(m.group(1), line_no)
                props, pos = {}, m.end()
                while pos < len(text):
                    prop = re.match(rf'\s+([A-Za-z][A-Za-z0-9_]*)\s+({_STRING})', text[pos:])
                    if not prop: raise WebSourceError(f"Line {line_no}: invalid component property assignment.")
                    key = prop.group(1)
                    if key in props: raise WebSourceError(f"Line {line_no}: duplicate component property {key!r}.")
                    props[key] = _string(prop.group(2), line_no)
                    pos += prop.end()
                fills = []
                if index < len(lines) and lines[index][1].lower().startswith("fill "):
                    fills = block({"end"}, depth + 1, "component_use")
                    if index >= len(lines) or lines[index][1].lower() != "end": raise WebSourceError(f"Line {line_no}: component use with fills needs 'end'.")
                    index += 1
                result.append({"kind": "ComponentUse", "name": name, "props": props, "children": fills, "line": line_no})
                continue
            if word == "color" and context == "theme":
                m = re.fullmatch(rf'color\s+({_IDENT})\s+({_STRING})', text, re.I)
                if not m: raise WebSourceError(f"Line {line_no}: write color primary \"#D6FF3F\".")
                token, value = m.group(1), _string(m.group(2), line_no)
                if token not in {"primary", "background", "surface", "text", "muted", "border"}:
                    raise WebSourceError(f"Line {line_no}: unknown color token {token!r}.")
                if not re.fullmatch(r"#[0-9A-Fa-f]{6}", value):
                    raise WebSourceError(f"Line {line_no}: color values must use #RRGGBB format.")
                result.append({"kind": "Color", "name": token, "value": value, "line": line_no})
                continue
            if word == "description" and context == "page":
                m = re.fullmatch(rf'description\s+({_STRING})', text, re.I)
                if not m: raise WebSourceError(f'Line {line_no}: write description "A concise page summary.".')
                result.append({"kind": "PageDescription", "text": _string(m.group(1), line_no), "line": line_no})
                continue
            if word == "canonical" and context == "page":
                m = re.fullmatch(rf'canonical\s+({_STRING})', text, re.I)
                if not m: raise WebSourceError(f'Line {line_no}: write canonical "https://example.com/page".')
                url = _string(m.group(1), line_no)
                if not re.fullmatch(r'https?://[^/\s]+(?:/[^\s]*)?', url, re.I):
                    raise WebSourceError(f"Line {line_no}: canonical must be an absolute HTTP(S) URL.")
                result.append({"kind": "PageCanonical", "url": url, "line": line_no})
                continue
            if word == "heading" and context not in {"site", "theme", "header", "nav", "footer"}:
                m = re.fullmatch(rf'heading\s+([1-6])\s+({_STRING})', text, re.I)
                if not m: raise WebSourceError(f"Line {line_no}: write heading 1 \"Welcome\".")
                result.append({"kind": "Heading", "level": int(m.group(1)), "text": _string(m.group(2), line_no), "line": line_no})
                continue
            if word == "text" and context not in {"site", "theme"}:
                m = re.fullmatch(rf'text\s+({_STRING})', text)
                if not m: raise WebSourceError(f"Line {line_no}: write text \"Your paragraph\".")
                result.append({"kind": "Text", "text": _string(m.group(1), line_no), "line": line_no})
                continue
            if word in {"link", "button"} and context not in {"site", "theme", "header", "nav", "footer"}:
                m = re.fullmatch(rf'{word}\s+({_STRING})\s+to\s+({_STRING})(?:\s+(primary|secondary|text))?', text, re.I)
                if not m: raise WebSourceError(f"Line {line_no}: write {word} \"Label\" to \"/route\".")
                label, target = _string(m.group(1), line_no), _string(m.group(2), line_no)
                node = {"kind": "Button" if word == "button" else "Link", "label": label, "to": target, "line": line_no}
                if word == "button": node["variant"] = (m.group(3) or "primary").lower()
                result.append(node)
                continue
            if word == "link" and context in {"nav", "footer"}:
                m = re.fullmatch(rf'link\s+({_STRING})\s+to\s+({_STRING})', text, re.I)
                if not m: raise WebSourceError(f"Line {line_no}: write link \"Shop\" to \"/shop\".")
                result.append({"kind": "Link", "label": _string(m.group(1), line_no), "to": _string(m.group(2), line_no), "line": line_no})
                continue
            if word == "image" and context not in {"site", "theme", "header", "nav", "footer"}:
                m = re.fullmatch(rf'image\s+({_IDENT})\s+alt\s+({_STRING})', text, re.I)
                if not m: raise WebSourceError(f"Line {line_no}: write image asset_id alt \"Description\".")
                result.append({"kind": "Image", "asset": m.group(1), "alt": _string(m.group(2), line_no), "decorative": False, "line": line_no})
                continue
            raise WebSourceError(f"Line {line_no}: unknown website instruction '{text.split()[0]}'.")
        return result

    tree = block(set(), 0, "root")
    if index != len(lines) or len(tree) != 1 or tree[0]["kind"] != "Site":
        raise WebSourceError("A website source must contain exactly one site block.")
    site = tree[0]
    themes = [n for n in site["children"] if n["kind"] == "Theme"]
    themes = [n for n in site["children"] if n["kind"] == "Theme"]
    pages = [n for n in site["children"] if n["kind"] == "Page"]
    components = [n for n in site["children"] if n["kind"] == "ComponentDefinition"]
    names = [n["name"] for n in components]
    if len(names) != len(set(names)): raise WebSourceError("Component names must be unique.")
    component_map = {n["name"]: n for n in components}
    for page in pages:
        for use in [n for n in page["children"] if n["kind"] == "ComponentUse"]:
            if use["name"] not in component_map: raise WebSourceError(f"Line {use['line']}: unknown component {use['name']!r}.")
            signature = {p["name"]: p["type"] for p in component_map[use["name"]]["parameters"]}
            expected, supplied = set(signature), set(use["props"])
            if expected != supplied:
                missing, extra = sorted(expected - supplied), sorted(supplied - expected)
                raise WebSourceError(f"Line {use['line']}: component {use['name']!r} properties mismatch; missing={missing}, unknown={extra}.")
            for key, value in use["props"].items():
                kind = signature[key]
                valid = kind == "text" or (kind == "number" and re.fullmatch(r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?", value)) or (kind == "boolean" and value in {"true", "false"}) or (kind == "route" and value.startswith("/") and not value.startswith("//"))
                if not valid: raise WebSourceError(f"Line {use['line']}: property {key!r} must be a valid {kind} value.")
                if len(value) > 1000: raise WebSourceError(f"Line {use['line']}: component properties are limited to 1000 characters.")
    def collect_slots(nodes: list[dict[str, Any]]) -> list[str]:
        found = []
        for node in nodes:
            if node["kind"] == "ComponentSlot": found.append(node["name"])
            found.extend(collect_slots(node.get("children", [])))
        return found
    for definition in components:
        declared = collect_slots(definition["children"])
        if len(declared) != len(set(declared)): raise WebSourceError(f"Component {definition['name']!r} declares duplicate slots.")
    for page in pages:
        if collect_slots(page["children"]): raise WebSourceError("Line " + str(page["line"]) + ": slots may only be declared inside components.")
    for page in pages:
        for use in [n for n in page["children"] if n["kind"] == "ComponentUse"]:
            declared = set(collect_slots(component_map[use["name"]]["children"]))
            fills = [n["name"] for n in use.get("children", [])]
            if len(fills) != len(set(fills)): raise WebSourceError(f"Line {use['line']}: duplicate slot fill.")
            unknown = sorted(set(fills) - declared)
            if unknown: raise WebSourceError(f"Line {use['line']}: component {use['name']!r} has no slot(s) {unknown}.")
    if len(themes) > 1: raise WebSourceError("A site may define only one theme block.")
    if not 1 <= len(pages) <= 100: raise WebSourceError("A site must define between 1 and 100 pages.")
    routes = [page["route"] for page in pages]
    for page in pages:
        route = page["route"]
        if route != "/" and not re.fullmatch(r"/[a-z0-9]+(?:-[a-z0-9]+)*(?:/[a-z0-9]+(?:-[a-z0-9]+)*)*", route):
            raise WebSourceError(f"Line {page['line']}: route must use lowercase URL-safe path segments, e.g. /about-us.")
    if len(set(routes)) != len(routes):
        raise WebSourceError("Page routes must be unique.")
    def validate_targets(nodes: list[dict[str, Any]]) -> None:
        for node in nodes:
            if node["kind"] in {"Link", "Button"} and node["to"].startswith("/") and node["to"] not in routes:
                raise WebSourceError(f"Line {node['line']}: link target {node['to']!r} does not match a page route.")
            validate_targets(node.get("children", []))
    for page in pages:
        validate_targets(page["children"])
    ast = {"kind": "WebsiteProgram", "version": "2", "body": site}
    return ast


def website_ast_to_ir(ast: dict[str, Any]) -> dict[str, Any]:
    """Lower the website AST v2 subset to the stable Web Document IR v1."""
    if ast.get("kind") != "WebsiteProgram" or ast.get("version") != "2":
        raise WebSourceError("Expected PRIMORA website AST version 2.")
    site_node = ast["body"]
    themes = [n for n in site_node["children"] if n["kind"] == "Theme"]
    pages = [n for n in site_node["children"] if n["kind"] == "Page"]
    tokens = themes[0]["tokens"] if themes else _PRESETS["minimal"]
    components = {n["name"]: n for n in site_node["children"] if n["kind"] == "ComponentDefinition"}
    routes = {n["route"] for n in pages}
    def expand(nodes: list[dict[str, Any]], depth: int = 0, stack: tuple[str, ...] = ()) -> list[dict[str, Any]]:
        if depth > 16: raise WebSourceError("Component expansion exceeds 16 levels.")
        output = []
        for node in nodes:
            if node["kind"] != "ComponentUse":
                copied = {k: expand(v, depth, stack) if k == "children" else v for k, v in node.items()}
                output.append(copied)
                continue
            if node["name"] in stack: raise WebSourceError("Component cycle detected: " + " -> ".join((*stack, node["name"])) + ".")
            definition = components[node["name"]]
            props = node["props"]
            def substitute(value: Any) -> Any:
                if isinstance(value, str):
                    def replace(match: re.Match) -> str:
                        key = match.group(1)
                        if key not in props: raise WebSourceError(f"Line {node['line']}: missing component property {key!r}.")
                        return props[key]
                    return re.sub(r"\{\{([A-Za-z][A-Za-z0-9_]*)\}\}", replace, value)
                if isinstance(value, list): return [substitute(x) for x in value]
                if isinstance(value, dict): return {k: substitute(v) for k, v in value.items()}
                return value
            if any(not isinstance(v, str) or len(v) > 1000 for v in props.values()): raise WebSourceError(f"Line {node['line']}: component properties must be text of at most 1000 characters.")
            fills = {fill["name"]: fill["children"] for fill in node.get("children", [])}
            def inject(child: dict[str, Any]) -> list[dict[str, Any]]:
                if child["kind"] == "ComponentSlot": return [substitute(item) for item in fills.get(child["name"], [])]
                copied = {k: ([item for sub in v for item in inject(sub)] if k == "children" else substitute(v)) for k, v in child.items()}
                return [copied]
            templates = [item for child in definition["children"] for item in inject(child)]
            output.extend(expand(templates, depth + 1, (*stack, node["name"])))
        for item in output:
            if item["kind"] in {"Link", "Button"} and item["to"].startswith("/") and item["to"] not in routes:
                raise WebSourceError(f"Line {item.get('line', 1)}: component-expanded link target {item['to']!r} does not match a page route.")
        return output
    def clean(node: dict[str, Any]) -> dict[str, Any]:
        kind = node["kind"]
        if kind == "Color": raise WebSourceError("Internal error: theme token leaked into page content.")
        out = {k: v for k, v in node.items() if k not in {"line", "children"}}
        if "children" in node: out["children"] = [clean(child) for child in node["children"]]
        return out
    return {
        "kind": "WebSite", "version": "1",
        "site": {
            "name": site_node["name"], "basePath": "/", "defaultLocale": "en",
            "theme": tokens,
            "pages": [{
                "route": page["route"], "title": page["title"] + " | " + site_node["name"],
                "description": next((b["text"] for b in page["children"] if b["kind"] == "PageDescription"), next((b["text"] for b in page["children"] if b["kind"] == "Text"), "")),
                **({"canonicalUrl": next(b["url"] for b in page["children"] if b["kind"] == "PageCanonical")} if any(b["kind"] == "PageCanonical" for b in page["children"]) else {}),
                "blocks": [clean(b) for b in expand([x for x in page["children"] if x["kind"] not in {"Color", "PageDescription", "PageCanonical"}])],
            } for page in pages],
        },
    }
