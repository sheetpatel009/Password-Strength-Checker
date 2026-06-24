from __future__ import annotations

from pathlib import Path


class Wordlist:
    """Load a newline-separated wordlist once and reuse it."""

    _cache: dict[Path, set[str]] = {}

    def __init__(self, file_path: str | Path):
        self.file_path = Path(file_path)
        self.words = self._load()

    def _load(self) -> set[str]:
        if self.file_path in self._cache:
            return self._cache[self.file_path]
        if not str(self.file_path) or not self.file_path.exists() or not self.file_path.is_file():
            self._cache[self.file_path] = set()
            return set()

        words = {
            line.strip().lower()
            for line in self.file_path.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.startswith("#")
        }
        self._cache[self.file_path] = words
        return words

    def contains(self, value: str) -> bool:
        return value.lower() in self.words
