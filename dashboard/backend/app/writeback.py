"""The only write path: stage, next_action and action_date on an application
note, plus one appended Activity log row.

The edit is textual, line by line, so everything else in the file (key order,
quoting, comments, the body) stays byte for byte as it was. A save is refused
when the file changed after the page loaded it (Obsidian or an agent wrote it),
and the new file is written to a temp file and renamed into place.
"""

from __future__ import annotations

import json
import os
import re
from datetime import date
from pathlib import Path
from typing import Any

import yaml

from .parsers import APPLICATIONS_DIR, STAGES
from .vault import Vault, VaultPathError, to_date

DATE_FIELDS = ("action_date", "applied", "screened", "interviewed", "offered", "closed", "verified", "interview_date")
EDITABLE = ("stage", "next_action") + DATE_FIELDS
# Moving to a stage stamps its milestone date when the note has none yet, so
# the funnel keeps the history after the stage moves on (e.g. to Rejected).
STAGE_MILESTONE = {
    "Applied": "applied",
    "Screen": "screened",
    "Interview": "interviewed",
    "Offer": "offered",
    "Rejected": "closed",
    "Withdrawn": "closed",
}
MAX_TEXT = 500


class WriteConflict(Exception):
    """The note changed on disk after the client read it."""


class WriteRefused(Exception):
    """The request is invalid or the folder is not writable."""


def _clean_text(value: Any, field: str) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"\s+", " ", s).strip()
    if len(s) > MAX_TEXT:
        raise WriteRefused(f"{field} is longer than {MAX_TEXT} characters")
    return s


def _format(field: str, value: str) -> str:
    if value == "":
        return f"{field}:"
    if field == "stage" or field in DATE_FIELDS:
        return f"{field}: {value}"
    # YAML double-quoted scalars accept JSON string escapes.
    return f"{field}: {json.dumps(value, ensure_ascii=False)}"


def validate_changes(changes: dict[str, Any]) -> dict[str, str]:
    out: dict[str, str] = {}
    for field, value in changes.items():
        if field not in EDITABLE:
            raise WriteRefused(f"{field} can't be edited from the dashboard")
        if value is None:
            continue
        if field == "stage":
            v = str(value).strip()
            if v not in STAGES:
                raise WriteRefused(f"stage must be one of {', '.join(STAGES)}")
            out[field] = v
        elif field in DATE_FIELDS:
            v = str(value).strip()
            if v and (not re.fullmatch(r"\d{4}-\d{2}-\d{2}", v) or to_date(v) is None):
                raise WriteRefused(f"{field} must be YYYY-MM-DD or empty")
            out[field] = v
        else:
            out[field] = _clean_text(value, field)
    return out


def _cell(value: Any) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip().replace("|", "\\|")


def set_frontmatter(lines: list[str], changes: dict[str, str]) -> list[str]:
    """lines is the whole file split into lines, starting with '---'."""
    if not lines or lines[0].strip() != "---":
        body = lines
        lines = ["---", "---"] + body
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration as exc:
        raise WriteRefused("the note's frontmatter has no closing ---") from exc
    for field, value in changes.items():
        new_line = _format(field, value)
        key_re = re.compile(rf"^{re.escape(field)}\s*:")
        idx = next((i for i in range(1, end) if key_re.match(lines[i])), None)
        if idx is None:
            lines.insert(end, new_line)
            end += 1
            continue
        # Drop continuation lines of a multi-line value (indented or list items).
        j = idx + 1
        while j < end and (lines[j].startswith((" ", "\t")) or lines[j].startswith("- ")):
            j += 1
        lines[idx:j] = [new_line]
        end -= j - idx - 1
    return lines


def append_activity(lines: list[str], row: dict[str, Any], today: date) -> list[str]:
    d = str(row.get("date") or today.isoformat()).strip()
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", d) or to_date(d) is None:
        raise WriteRefused("activity date must be YYYY-MM-DD")
    action = _cell(row.get("action"))
    if not action:
        raise WriteRefused("activity row needs an action")
    if len(action) > MAX_TEXT or len(_cell(row.get("outcome"))) > MAX_TEXT:
        raise WriteRefused(f"activity text is longer than {MAX_TEXT} characters")
    new_row = f"| {d} | {action} | {_cell(row.get('outcome'))} |"

    head = next((i for i, l in enumerate(lines) if re.match(r"^##\s+Activity log\s*$", l, re.I)), None)
    if head is None:
        block = ["## Activity log", "", "| Date | Action | Outcome |", "| --- | --- | --- |", new_row, ""]
        nxt = next((i for i, l in enumerate(lines) if re.match(r"^##\s+Next step", l, re.I)), None)
        if nxt is None:
            if lines and lines[-1].strip():
                lines.append("")
            return lines + block
        return lines[:nxt] + block + lines[nxt:]

    # Find the table inside the section (stop at the next heading).
    i = head + 1
    last_row = None
    while i < len(lines) and not re.match(r"^#{1,6}\s", lines[i]):
        if lines[i].strip().startswith("|"):
            last_row = i
        elif last_row is not None and lines[i].strip():
            break
        i += 1
    if last_row is None:
        insert = ["", "| Date | Action | Outcome |", "| --- | --- | --- |", new_row]
        return lines[: head + 1] + insert + lines[head + 1 :]
    return lines[: last_row + 1] + [new_row] + lines[last_row + 1 :]


def _last_activity_date(lines: list[str]) -> str | None:
    head = next((i for i, l in enumerate(lines) if re.match(r"^##\s+Activity log\s*$", l, re.I)), None)
    if head is None:
        return None
    dates = []
    for l in lines[head + 1 :]:
        if re.match(r"^#{1,6}\s", l):
            break
        m = re.match(r"^\|\s*(\d{4}-\d{2}-\d{2})\s*\|", l)
        if m:
            dates.append(m.group(1))
    return max(dates) if dates else None


def _current_meta(lines: list[str]) -> dict[str, Any]:
    if not lines or lines[0].strip() != "---":
        return {}
    end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
    if end is None:
        return {}
    try:
        meta = yaml.safe_load("\n".join(lines[1:end]))
    except yaml.YAMLError:
        return {}
    return meta if isinstance(meta, dict) else {}


def application_path(vault: Vault, rel: str) -> Path:
    path = vault.resolve(rel)
    apps = (vault.root / APPLICATIONS_DIR).resolve()
    if path.parent != apps:
        raise VaultPathError("only notes directly in trackers/applications can be edited")
    if not path.is_file():
        raise VaultPathError("note not found")
    return path


def edit_application(
    vault: Vault,
    rel: str,
    expected_mtime_ns: str,
    changes: dict[str, Any],
    activity: dict[str, Any] | None,
    today: date,
) -> Path:
    path = application_path(vault, rel)
    if not os.access(path.parent, os.W_OK):
        raise WriteRefused("the applications folder is mounted read-only")
    clean = validate_changes(changes)
    if not clean and not activity:
        raise WriteRefused("nothing to change")

    st = path.stat()
    if str(st.st_mtime_ns) != str(expected_mtime_ns):
        raise WriteConflict("the note changed after you opened it")
    raw_bytes = path.read_bytes()
    try:
        raw = raw_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise WriteRefused("the note is not UTF-8 text") from exc
    newline = "\r\n" if "\r\n" in raw else "\n"
    trailing = raw.endswith(("\n", "\r\n"))
    lines = raw.splitlines()

    if "stage" in clean:
        meta = _current_meta(lines)
        # Leaving a stage whose milestone was never dated (older notes):
        # stamp it with the latest Activity log date, the best record of when
        # the role was at that stage, else today.
        old_field = STAGE_MILESTONE.get(str(meta.get("stage", "")).strip())
        if old_field and old_field != "closed" and old_field not in clean and not meta.get(old_field):
            clean[old_field] = _last_activity_date(lines) or today.isoformat()
        field = STAGE_MILESTONE.get(clean["stage"])
        if field and field not in clean and not meta.get(field):
            clean[field] = today.isoformat()
    if clean:
        lines = set_frontmatter(lines, clean)
    if activity:
        lines = append_activity(lines, activity, today)

    new = newline.join(lines) + (newline if trailing or not raw else "")
    # The edited frontmatter must still parse.
    fm_end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    try:
        yaml.safe_load("\n".join(lines[1:fm_end]))
    except yaml.YAMLError as exc:
        raise WriteRefused("the edit would break the note's frontmatter") from exc

    tmp = path.with_name(f".{path.name}.dashboard-tmp")
    with open(tmp, "w", encoding="utf-8", newline="") as fh:
        fh.write(new)
        fh.flush()
        os.fsync(fh.fileno())
    try:
        os.chmod(tmp, st.st_mode & 0o7777)
    except OSError:
        pass
    if path.stat().st_mtime_ns != st.st_mtime_ns:
        tmp.unlink(missing_ok=True)
        raise WriteConflict("the note changed while saving")
    os.replace(tmp, path)
    vault.invalidate(path)
    return path
