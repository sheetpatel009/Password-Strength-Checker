from __future__ import annotations

import math
import re
import secrets
import string
from datetime import datetime, timezone
from pathlib import Path

from .config import (
    AMBIGUOUS,
    COMMON_PATTERNS,
    DEFAULT_LENGTH,
    KEYBOARD_RUNS,
    MEMORABLE_WORDS,
    MIN_LENGTH,
    SPECIALS,
)
from .models import StrengthResult
from .wordlist import Wordlist


class PasswordStrength:
    """Analyze passwords and generate safer alternatives."""

    def __init__(
        self,
        weak_wordlist_path: str | Path = "weak_passwords.txt",
        banned_wordlist_path: str | Path = "banned_passwords.txt",
    ) -> None:
        self.weak_wordlist = Wordlist(weak_wordlist_path)
        self.banned_wordlist = Wordlist(banned_wordlist_path)

    def analyze(self, password: str) -> StrengthResult:
        checks = self._build_checks(password)
        entropy = self._estimate_entropy(password)
        score = self._score(password, entropy, checks)
        return StrengthResult(
            label=self._label(score),
            score=score,
            entropy_bits=round(entropy, 1),
            crack_time_hint=self._crack_time_hint(entropy),
            checks=checks,
            feedback=self._feedback(password, checks, entropy),
            generated_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
        )

    def generate(self, length: int = DEFAULT_LENGTH, *, memorable: bool = False) -> str:
        if length < MIN_LENGTH:
            raise ValueError(f"Length must be at least {MIN_LENGTH} characters.")
        return self._generate_memorable() if memorable else self._generate_random(length)

    def _build_checks(self, password: str) -> dict[str, bool]:
        return {
            "12+ characters": len(password) >= MIN_LENGTH,
            "16+ characters": len(password) >= 16,
            "uppercase": bool(re.search(r"[A-Z]", password)),
            "lowercase": bool(re.search(r"[a-z]", password)),
            "number": bool(re.search(r"\d", password)),
            "symbol": bool(re.search(rf"[{re.escape(SPECIALS)}]", password)),
            "not common": not self._is_common(password),
            "not repeated": not self._has_repeated_pattern(password),
            "not sequential": not self._has_sequence(password),
        }

    def _generate_random(self, length: int) -> str:
        pools = [string.ascii_lowercase, string.ascii_uppercase, string.digits, SPECIALS]
        alphabet = "".join(ch for ch in "".join(pools) if ch not in AMBIGUOUS)
        chars = [secrets.choice(pool) for pool in pools]
        chars.extend(secrets.choice(alphabet) for _ in range(length - len(chars)))
        secrets.SystemRandom().shuffle(chars)
        return "".join(chars)

    def _generate_memorable(self) -> str:
        words = [secrets.choice(MEMORABLE_WORDS).title() for _ in range(3)]
        return f"{words[0]}-{words[1]}-{words[2]}-{secrets.randbelow(90) + 10}{secrets.choice(SPECIALS)}"

    def _score(self, password: str, entropy: float, checks: dict[str, bool]) -> int:
        if not password:
            return 0

        score = min(100, int(entropy * 1.35))
        score += sum(4 for key in ("uppercase", "lowercase", "number", "symbol") if checks[key])
        score += 8 if checks["16+ characters"] else 0

        penalties = {
            "12+ characters": 30,
            "not common": 55,
            "not repeated": 25,
            "not sequential": 20,
        }
        for key, penalty in penalties.items():
            if not checks[key]:
                score -= penalty

        return max(0, min(100, score))

    def _feedback(self, password: str, checks: dict[str, bool], entropy: float) -> list[str]:
        if not password:
            return ["Enter a password to see a private local analysis."]

        rules = [
            (not checks["12+ characters"], f"Use at least {MIN_LENGTH} characters; 16+ is better in 2026."),
            (not checks["uppercase"], "Add at least one uppercase letter."),
            (not checks["lowercase"], "Add at least one lowercase letter."),
            (not checks["number"], "Add a number."),
            (not checks["symbol"], "Add a symbol such as !, #, %, or ?."),
            (not checks["not common"], "Avoid leaked, banned, or very common passwords."),
            (not checks["not repeated"], "Avoid repeated chunks like aaa, 1111, or abcabc."),
            (not checks["not sequential"], "Avoid keyboard or numeric sequences like qwerty or 123456."),
            (entropy < 60, "Prefer a longer passphrase or a generated password."),
        ]
        tips = [message for failed, message in rules if failed]
        return tips or ["Looks good. Use a unique password and store it in a password manager."]

    def _estimate_entropy(self, password: str) -> float:
        pool = 0
        pool += 26 if re.search(r"[a-z]", password) else 0
        pool += 26 if re.search(r"[A-Z]", password) else 0
        pool += 10 if re.search(r"\d", password) else 0
        pool += len(SPECIALS) if re.search(rf"[{re.escape(SPECIALS)}]", password) else 0
        allowed = string.ascii_letters + string.digits + SPECIALS
        pool += 12 if re.search(rf"[^{re.escape(allowed)}]", password) else 0
        return 0.0 if not password or pool == 0 else len(password) * math.log2(pool)

    def _is_common(self, password: str) -> bool:
        normalized = password.lower().strip()
        return (
            normalized in COMMON_PATTERNS
            or any(pattern in normalized for pattern in COMMON_PATTERNS)
            or self.weak_wordlist.contains(normalized)
            or self.banned_wordlist.contains(normalized)
        )

    @staticmethod
    def _label(score: int) -> str:
        if score >= 85:
            return "Excellent"
        if score >= 70:
            return "Strong"
        if score >= 50:
            return "Fair"
        if score >= 30:
            return "Weak"
        return "Very Weak"

    @staticmethod
    def _has_repeated_pattern(password: str) -> bool:
        return bool(re.search(r"(.)\1{2,}", password)) or bool(re.fullmatch(r"(.{2,6})\1+", password))

    @staticmethod
    def _has_sequence(password: str) -> bool:
        value = password.lower()
        for run in KEYBOARD_RUNS:
            for size in range(4, min(8, len(run)) + 1):
                if any(run[i : i + size] in value for i in range(len(run) - size + 1)):
                    return True
        return False

    @staticmethod
    def _crack_time_hint(entropy: float) -> str:
        if entropy < 35:
            return "instant to minutes"
        if entropy < 50:
            return "hours to days"
        if entropy < 65:
            return "weeks to months"
        if entropy < 80:
            return "years"
        return "centuries+"
