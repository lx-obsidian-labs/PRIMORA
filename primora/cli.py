"""Command-line interface for the PRIMORA language prototype."""
from __future__ import annotations
import argparse
import sys
from pathlib import Path
from language.ast_runtime import PrimoraRuntimeError, execute
from language.parser import ParseError, parse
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
    args = parser.parse_args(argv)
    if args.command is None:
        parser.print_help()
        return 0
    try:
        program = parse(_read_source(args.file))
        if args.command == "check":
            print(f"OK: {args.file} is valid PRIMORA syntax.")
            return 0
        result = execute(program, input_fn=lambda prompt: input(prompt))
        for line in result.output:
            print(line)
        return 0
    except (ValueError, ParseError, PrimoraRuntimeError, EOFError, KeyboardInterrupt) as exc:
        if isinstance(exc, KeyboardInterrupt):
            print("\\nPRIMORA: execution interrupted.", file=sys.stderr)
        elif isinstance(exc, EOFError):
            print("PRIMORA: input ended before the program received an answer.", file=sys.stderr)
        else:
            print(f"PRIMORA: {exc}", file=sys.stderr)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
