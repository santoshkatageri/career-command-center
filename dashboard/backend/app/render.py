"""Note viewer and search.

Markdown is rendered with raw HTML disabled. Wikilinks and relative links to
other notes become in-app links; anything else in the vault gets an
obsidian:// link so it opens in Obsidian.
"""

from __future__ import annotations

import posixpath
import re
from typing import Any
from urllib.parse import quote, unquote

from markdown_it import MarkdownIt

from .vault import Note, Vault

EMBED_OR_LINK_RE = re.compile(r"!?\[\[([^\]|#]+)(#[^\]|]*)?(?:\|([^\]]*))?\]\]")


def obsidian_url(vault_name: str, rel: str) -> str:
    file = rel[:-3] if rel.lower().endswith(".md") else rel
    return f"obsidian://open?vault={quote(vault_name)}&file={quote(file)}"


def note_route(rel: str) -> str:
    return "#/note?path=" + quote(rel)


class Renderer:
    def __init__(self, vault: Vault, vault_name: str):
        self.vault = vault
        self.vault_name = vault_name

    def _index(self) -> dict[str, str]:
        idx: dict[str, str] = {}
        for p in self.vault.all_paths():
            rel = self.vault.rel(p)
            idx.setdefault(p.stem.lower(), rel)
            idx.setdefault(rel[:-3].lower(), rel)
        return idx

    def render(self, note: Note) -> dict[str, Any]:
        index = self._index()
        base_dir = posixpath.dirname(note.path)

        def wikilink(m: re.Match[str]) -> str:
            target = m.group(1).strip()
            label = (m.group(3) or target).strip().replace("]", "")
            rel = index.get(target.lower()) or index.get(target.lower().removesuffix(".md"))
            if rel:
                return f"[{label}]({note_route(rel)})"
            return f"[{label}]({obsidian_url(self.vault_name, target)})"

        body = EMBED_OR_LINK_RE.sub(wikilink, note.body)
        md = MarkdownIt("commonmark", {"html": False, "linkify": False}).enable(["table", "strikethrough"])

        def link_open(renderer, tokens, idx, options, env):
            tok = tokens[idx]
            href = tok.attrGet("href") or ""
            if href and not re.match(r"^[a-z][a-z0-9+.-]*:|^#", href, re.I):
                target = posixpath.normpath(posixpath.join(base_dir, unquote(href)))
                if not target.startswith(".."):
                    if target.lower().endswith(".md"):
                        tok.attrSet("href", note_route(target))
                    else:
                        tok.attrSet("href", obsidian_url(self.vault_name, target))
            elif href.startswith(("http://", "https://")):
                tok.attrSet("target", "_blank")
                tok.attrSet("rel", "noopener noreferrer")
            return renderer.renderToken(tokens, idx, options, env)

        md.add_render_rule("link_open", link_open)
        return {
            "path": note.path,
            "title": note.stem,
            "meta": {k: (v.isoformat() if hasattr(v, "isoformat") else v) for k, v in note.meta.items()},
            "html": md.render(body),
            "obsidian_url": obsidian_url(self.vault_name, note.path),
            "meta_error": note.meta_error,
        }

    def search(self, q: str, limit: int = 40) -> list[dict[str, Any]]:
        q = q.strip().lower()
        if len(q) < 2:
            return []
        hits = []
        for p in self.vault.all_paths():
            note = self.vault.get(self.vault.rel(p))
            if note is None:
                continue
            name_hit = q in note.stem.lower()
            body_l = note.body.lower()
            pos = body_l.find(q)
            if not name_hit and pos < 0:
                continue
            snippet = ""
            if pos >= 0:
                start = max(0, pos - 60)
                snippet = re.sub(r"\s+", " ", note.body[start : pos + len(q) + 80]).strip()
            hits.append((0 if name_hit else 1, -note.mtime_ns, {"path": note.path, "title": note.stem, "snippet": snippet}))
        hits.sort(key=lambda h: (h[0], h[1]))
        return [h[2] for h in hits[:limit]]
