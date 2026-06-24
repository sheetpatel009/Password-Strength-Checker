from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class StrengthResult:
    """User-safe password analysis result. Raw passwords are never stored."""

    label: str
    score: int
    entropy_bits: float
    crack_time_hint: str
    checks: dict[str, bool]
    feedback: list[str]
    generated_at: str
