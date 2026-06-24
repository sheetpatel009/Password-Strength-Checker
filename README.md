# Password Strength Checker

A modern, local-first password strength checker with a clean 2026-style desktop UI and a practical CLI.

The project is intentionally simple: standard library only, no web calls, no password storage, and a cleaner refactored module structure.

## What's new

- **Refactored codebase** split into focused modules
- **Modern Tk themed UI** with dark dashboard-style layout
- **Live strength analysis** while typing
- **Clear score out of 100** with entropy and crack-time hint
- **Safer password generation** using Python's `secrets` module
- **Memorable passphrase generator** for human-friendly passwords
- **Local-only privacy**: no network requests and no raw password export
- **Safe JSON report export** that stores length, score, and feedback only
- **Modern CLI subcommands** for scripts and terminal usage
- **No third-party dependency required**

## Requirements

- Python 3.10+
- Tkinter for GUI mode
  - Usually included with Python desktop installs
  - CLI mode still works if Tkinter is unavailable

## Project structure

```text
password_strength_checker.py      # Backward-compatible app entry point
password_strength/
  __init__.py                     # Package exports
  __main__.py                     # python -m password_strength entry point
  analyzer.py                     # Core password analysis + generation
  cli.py                          # Command-line interface
  config.py                       # Constants and policy values
  gui.py                          # Tkinter GUI
  models.py                       # StrengthResult dataclass
  wordlist.py                     # Cached wordlist loader
tests/test_password_strength.py   # Basic regression tests
weak_passwords.txt                # Common weak passwords
banned_passwords.txt              # Banned/leaked-style password examples
```

## Run the app

```bash
python password_strength_checker.py
```

You can also run the package directly:

```bash
python -m password_strength
```

## CLI usage

Check a password:

```bash
python password_strength_checker.py check "CorrectHorseBatteryStaple2026!"
```

Return JSON:

```bash
python password_strength_checker.py check "CorrectHorseBatteryStaple2026!" --json
```

Generate a strong random password:

```bash
python password_strength_checker.py generate --length 18
```

Generate a memorable passphrase:

```bash
python password_strength_checker.py generate --memorable
```

Open the simple interactive CLI:

```bash
python password_strength_checker.py --cli
```

## Run tests

```bash
python -m unittest discover -s tests
```

## How scoring works

The checker combines simple, transparent local checks:

- Length: 12+ minimum, 16+ recommended
- Uppercase, lowercase, number, and symbol coverage
- Common, banned, and weak password detection from local wordlists
- Repeated pattern detection
- Keyboard and numeric sequence detection
- Entropy estimate based on character pool and length

## Security notes

- Password analysis is local only
- Generated passwords use `secrets`, not `random`
- Exported reports do **not** contain raw passwords
- No telemetry, tracking, or external API calls
- Use a password manager and unique passwords for each account

## License

This project is licensed under the GPL 3.0 License. See [LICENSE](LICENSE) for details.
