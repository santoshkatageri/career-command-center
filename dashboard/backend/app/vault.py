"""Read-side access to the vault: markdown notes with YAML frontmatter.

Every request re-checks files by modification time and reuses the parsed copy
when nothing changed. There is no database and no file watcher: watchers are
unreliable through Docker Desktop bind mounts on macOS, and a full scan of a
vault this size takes milliseconds.
"""

from __future__ import annotations

import os
import re
import threading
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path, PurePosixPath
from typing import Any

import frontmatter
import yaml

SKIP_DIRS = {".obsidian", ".git", ".trash", "node_modules"}
DATE_RE = re.compile(r"(\d{4})-(\d{2})-(\d{2})")


class VaultPathError(ValueError):
    """A path that is outside the vault or not a markdown note."""


@dataclass
class Note:
    path: str  # posix path relative to the vault root
    meta: dict[str, Any]
    body: str
    mtime_ns: int
    meta_error: str | None = None
    _lines: list[str] | None = field(default=None, repr=False)

    @property
    def stem(self) -> str:
        return PurePosixPath(self.path).stem

    @property
    def mtime_date(self) -> date:
        return datetime.fromtimestamp(self.mtime_ns / 1e9).date()


def to_date(value: Any) -> date | None:
    """Turn a frontmatter value (date, datetime or string) into a date."""
    if value is None or value == "":
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    m = DATE_RE.search(str(value))
    if not m:
        return None
    try:
        return date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return None


def to_number(value: Any) -> float | None:
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    m = re.search(r"-?\d+(?:\.\d+)?", str(value))
    return float(m.group(0)) if m else None


def text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    return str(value).strip()


def parse_note(rel: str, raw: str, mtime_ns: int) -> Note:
    try:
        post = frontmatter.loads(raw)
        meta = dict(post.metadata) if isinstance(post.metadata, dict) else {}
        return Note(rel, meta, post.content, mtime_ns)
    except (yaml.YAMLError, ValueError) as exc:
        # Keep the note readable even when its frontmatter is broken.
        body = raw
        if raw.startswith("---"):
            parts = raw.split("\n---", 1)
            body = parts[1].split("\n", 1)[1] if len(parts) > 1 and "\n" in parts[1] else raw
        return Note(rel, {}, body, mtime_ns, meta_error=str(exc).splitlines()[0])


class Vault:
    def __init__(self, root: Path):
        self.root = root.resolve()
        self._cache: dict[str, tuple[int, int, Note]] = {}
        self._lock = threading.Lock()

    # ---- paths -------------------------------------------------------
    def resolve(self, rel: str) -> Path:
        """Map a vault-relative path to an absolute one, refusing escapes."""
        if not rel or "\x00" in rel:
            raise VaultPathError("empty path")
        candidate = (self.root / rel).resolve()
        if candidate != self.root and self.root not in candidate.parents:
            raise VaultPathError("path is outside the vault")
        if candidate.suffix.lower() != ".md":
            raise VaultPathError("only markdown notes can be read")
        if any(part in SKIP_DIRS for part in candidate.relative_to(self.root).parts):
            raise VaultPathError("hidden folder")
        return candidate

    def rel(self, path: Path) -> str:
        return path.resolve().relative_to(self.root).as_posix()

    def exists(self, rel_dir: str) -> bool:
        return (self.root / rel_dir).is_dir()

    # ---- reading -----------------------------------------------------
    def get(self, rel: str) -> Note | None:
        try:
            path = self.resolve(rel)
        except VaultPathError:
            return None
        return self._load(path)

    def _load(self, path: Path) -> Note | None:
        try:
            st = path.stat()
        except FileNotFoundError:
            return None
        key = str(path)
        with self._lock:
            hit = self._cache.get(key)
            if hit and hit[0] == st.st_mtime_ns and hit[1] == st.st_size:
                return hit[2]
        try:
            raw = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            return None
        note = parse_note(self.rel(path), raw, st.st_mtime_ns)
        with self._lock:
            self._cache[key] = (st.st_mtime_ns, st.st_size, note)
        return note

    def notes(self, rel_dir: str, recursive: bool = False) -> list[Note]:
        base = self.root / rel_dir
        if not base.is_dir():
            return []
        out: list[Note] = []
        for path in self._walk(base, recursive):
            note = self._load(path)
            if note is not None:
                out.append(note)
        out.sort(key=lambda n: n.path)
        return out

    def all_paths(self) -> list[Path]:
        return list(self._walk(self.root, True))

    def _walk(self, base: Path, recursive: bool):
        try:
            entries = list(os.scandir(base))
        except OSError:
            return
        for entry in entries:
            if entry.name.startswith(".") or entry.name in SKIP_DIRS:
                continue
            if entry.is_dir(follow_symlinks=False):
                if recursive:
                    yield from self._walk(Path(entry.path), True)
            elif entry.name.lower().endswith(".md"):
                yield Path(entry.path)

    def invalidate(self, path: Path) -> None:
        with self._lock:
            self._cache.pop(str(path.resolve()), None)
