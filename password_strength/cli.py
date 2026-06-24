from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from typing import Iterable

from .analyzer import PasswordStrength
from .config import APP_NAME, DEFAULT_LENGTH, MIN_LENGTH
from .models import StrengthResult


class PasswordStrengthCLI:
    """Small wrapper around the analyzer for terminal output."""

    def __init__(self) -> None:
        self.service = PasswordStrength()

    def check(self, password: str, *, output_json: bool = False) -> StrengthResult:
        result = self.service.analyze(password)
        if output_json:
            print(json.dumps(asdict(result), indent=2))
        else:
            print(f"Strength: {result.label} ({result.score}/100)")
            print(f"Entropy: {result.entropy_bits} bits")
            print(f"Crack-time hint: {result.crack_time_hint}")
            print("\nFeedback:")
            for item in result.feedback:
                print(f"- {item}")
        return result

    def generate(self, length: int, *, memorable: bool = False, output_json: bool = False) -> str:
        password = self.service.generate(length, memorable=memorable)
        if output_json:
            payload = {"password": password, "analysis": asdict(self.service.analyze(password))}
            print(json.dumps(payload, indent=2))
        else:
            print(password)
            print()
            self.check(password)
        return password


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Modern local password strength checker")
    subparsers = parser.add_subparsers(dest="command")

    check = subparsers.add_parser("check", help="Check a password")
    check.add_argument("password", help="Password to check")
    check.add_argument("--json", action="store_true", help="Print machine-readable JSON")

    generate = subparsers.add_parser("generate", help="Generate a password")
    generate.add_argument("--length", type=int, default=DEFAULT_LENGTH, help=f"Length, minimum {MIN_LENGTH}")
    generate.add_argument("--memorable", action="store_true", help="Generate a readable passphrase")
    generate.add_argument("--json", action="store_true", help="Print machine-readable JSON")

    parser.add_argument("--cli", action="store_true", help="Open simple interactive CLI")
    return parser


def interactive_cli(cli: PasswordStrengthCLI) -> None:
    while True:
        print(f"\n{APP_NAME}")
        print("1. Check password")
        print("2. Generate password")
        print("3. Generate memorable passphrase")
        print("4. Exit")
        choice = input("Choose 1-4: ").strip()
        if choice == "1":
            cli.check(input("Password: "))
        elif choice == "2":
            cli.generate(_ask_length(), memorable=False)
        elif choice == "3":
            cli.generate(DEFAULT_LENGTH, memorable=True)
        elif choice == "4":
            print("Goodbye!")
            return
        else:
            print("Invalid option.")


def _ask_length() -> int:
    value = input(f"Length [{DEFAULT_LENGTH}]: ").strip()
    if not value:
        return DEFAULT_LENGTH
    try:
        return max(MIN_LENGTH, int(value))
    except ValueError:
        print(f"Invalid length. Using {DEFAULT_LENGTH}.")
        return DEFAULT_LENGTH


def main(argv: Iterable[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)
    cli = PasswordStrengthCLI()

    if args.command == "check":
        cli.check(args.password, output_json=args.json)
        return 0
    if args.command == "generate":
        try:
            cli.generate(args.length, memorable=args.memorable, output_json=args.json)
        except ValueError as error:
            parser.error(str(error))
        return 0
    if args.cli:
        interactive_cli(cli)
        return 0

    from .gui import run_gui
    return run_gui()
