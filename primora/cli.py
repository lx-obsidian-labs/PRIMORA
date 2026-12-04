"""Command-line interface for the PRIMORA language prototype."""
from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path
from language.ast_runtime import PrimoraRuntimeError, execute
from language.parser import ParseError, parse
from language.web_renderer import build_static_site
from language.web_source import WebSourceError, parse_web_source, website_ast_to_ir
from language.web_ir import validate_web_ir
from . import __version__

def _read_source(filename: str) -> str:
    try:
        source = Path(filename).read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        raise ValueError(f"Cannot read '{filename}': {exc}") from None
    if len(source) > 50_000:
        raise ValueError("Source file exceeds the 50,000-character limit.")
    return source

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="pri", description="PRIMORA language command-line tools")
    parser.add_argument("--version", action="version", version=f"PRIMORA {__version__}")
    commands = parser.add_subparsers(dest="command")
    run_parser = commands.add_parser("run", help="parse and run a .pri program")
    run_parser.add_argument("file", help="path to a .pri source file")
    check_parser = commands.add_parser("check", help="check .pri syntax without executing it")
    check_parser.add_argument("file", help="path to a .pri source file")
    web_parser = commands.add_parser("build-web", help="build a static site from native .pri website source or Web Document IR JSON")
    web_parser.add_argument("file", help="path to a .pri website source file or Web Document IR .json file")
    web_parser.add_argument("--out", default="dist", help="output directory (default: dist)")
    web_parser.add_argument("--assets-dir", help="directory containing local image assets")
    web_parser.add_argument("--asset-manifest", help="JSON map of logical asset IDs to relative asset paths")
    args = parser.parse_args(argv)
    if args.command is None:
        parser.print_help()
        return 0
    try:
        if args.command == "build-web":
            source_path = Path(args.file)
            try:
                raw = source_path.read_text(encoding="utf-8")
            except (OSError, UnicodeError) as exc:
                raise ValueError(f"Cannot read '{args.file}': {exc}") from None
            if len(raw) > 5_000_000:
                raise ValueError("Web Document IR file exceeds the 5 MB limit.")
            if source_path.suffix.lower() == ".pri":
                website_ast = parse_web_source(raw)
                document = website_ast_to_ir(website_ast)
                print("Parsed PRIMORA Website AST v2 and lowered it to Web Document IR v1.")
            else:
                document = json.loads(raw)
            validate_web_ir(document)
            asset_manifest = None
            if args.asset_manifest:
                manifest_path = Path(args.asset_manifest)
                manifest_text = manifest_path.read_text(encoding="utf-8")
                if len(manifest_text) > 1_000_000:
                    raise ValueError("Asset manifest exceeds the 1 MB limit.")
                asset_manifest = json.loads(manifest_text)
                if not isinstance(asset_manifest, dict):
                    raise ValueError("Asset manifest must be a JSON object.")
            result = build_static_site(document, args.out, asset_manifest=asset_manifest, assets_dir=args.assets_dir)
            print(f"Built {result['pages']} pages into {args.out}")
            print(f"Generated {len(result['files'])} site files and {len(result['assets'])} assets.")
            return 0
        source_text = _read_source(args.file)
        if args.command == "check":
            first_statement = next((line.strip() for line in source_text.splitlines() if line.strip() and not line.lstrip().startswith("#")), "")
            if Path(args.file).suffix.lower() == ".pri" and first_statement.lower().startswith("site "):
                website_ast = parse_web_source(source_text)
                validate_web_ir(website_ast_to_ir(website_ast))
                print(f"OK: {args.file} is valid PRIMORA Website AST v2 syntax.")
            else:
                parse(source_text)
                print(f"OK: {args.file} is valid PRIMORA syntax.")
            return 0
        program = parse(source_text)
        result = execute(program, inputs=lambda prompt: input(prompt))
        for line in result.output:
            print(line)
        return 0
    except (ValueError, ParseError, PrimoraRuntimeError, WebSourceError, EOFError, KeyboardInterrupt) as exc:
        if isinstance(exc, KeyboardInterrupt):
            print("PRIMORA: execution interrupted.", file=sys.stderr)
        elif isinstance(exc, EOFError):
            print("PRIMORA: input ended before the program received an answer.", file=sys.stderr)
        else:
            print(f"PRIMORA: {exc}", file=sys.stderr)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
