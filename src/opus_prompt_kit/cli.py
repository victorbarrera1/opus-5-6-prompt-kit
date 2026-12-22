"""Command line for opus-prompt-kit."""

from __future__ import annotations

import argparse
import json
import sys
import textwrap
from pathlib import Path

from .kit import compose, find_scheduled_updates, find_style_rules, load_snippets, relay_message


def _list(_: argparse.Namespace) -> int:
    for snippet in load_snippets().values():
        print(f"{snippet.id:<18} {snippet.title}")
        print(f"{'':<18} where: {snippet.where}")
    return 0


def _show(args: argparse.Namespace) -> int:
    snippets = load_snippets()
    if args.id not in snippets:
        print(f"Unknown snippet: {args.id}. Run 'opus-prompt-kit list'.", file=sys.stderr)
        return 2
    s = snippets[args.id]
    print(f"{s.title}\n")
    print(f"When:   {s.when}")
    print(f"Where:  {s.where}")
    print(f"Effect: {s.effect}")
    for caveat in s.caveats:
        print(f"Note:   {caveat}")
    print(f"Source: {s.source}\n")
    print(textwrap.fill(s.text, 96))
    return 0


def _compose(args: argparse.Namespace) -> int:
    base = Path(args.base).read_text(encoding="utf-8") if args.base else ""
    try:
        result = compose(args.ids, base=base, coding=args.coding)
    except KeyError as error:
        print(f"Unknown snippet: {error}", file=sys.stderr)
        return 2
    print(result.system)
    for snippet in result.elsewhere:
        print(f"\n# Not in the system prompt. Send '{snippet.id}' in {snippet.where}:", file=sys.stderr)
    for warning in result.warnings:
        print(f"⚠ {warning}", file=sys.stderr)
    return 0


def _relay(args: argparse.Namespace) -> int:
    print(json.dumps(relay_message(args.text, args.source), ensure_ascii=False, indent=2))
    return 0


def _check(args: argparse.Namespace) -> int:
    prompt = Path(args.file).read_text(encoding="utf-8")
    style = find_style_rules(prompt)
    schedule = find_scheduled_updates(prompt)
    for number, line in style:
        print(f"{args.file}:{number}: possible outdated style rule: {line}")
    if style:
        print("Anthropic suggests removing rules that tell the model to drop grammar for brevity.")
    for number, line in schedule:
        print(f"{args.file}:{number}: status messages on a schedule: {line}")
    if schedule:
        print(
            "Anthropic suggests prompting for progress updates instead: opus-prompt-kit show progress-updates"
        )
    if style or schedule:
        return 1
    print("✓ No outdated style rules or scheduled status messages found.")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="opus-prompt-kit", description="Prompts for Claude Opus 5.6.")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("list", help="list the snippets").set_defaults(func=_list)
    show = sub.add_parser("show", help="show one snippet with its effect and source")
    show.add_argument("id")
    show.set_defaults(func=_show)
    comp = sub.add_parser("compose", help="build a system prompt from snippets")
    comp.add_argument("ids", nargs="+")
    comp.add_argument("--base", help="file with your current system prompt")
    comp.add_argument("--coding", action="store_true", help="warn about snippets not meant for coding")
    comp.set_defaults(func=_compose)
    relay = sub.add_parser("relay", help="wrap text as a mid-conversation system message")
    relay.add_argument("text")
    relay.add_argument("--source", choices=["app", "user"], default="app")
    relay.set_defaults(func=_relay)
    check = sub.add_parser(
        "check", help="find outdated style rules and scheduled status messages in a system prompt"
    )
    check.add_argument("file")
    check.set_defaults(func=_check)
    args = parser.parse_args(argv)
    return args.func(args)
