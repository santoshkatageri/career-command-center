"""Runtime settings, all from environment variables."""

from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo


@dataclass(frozen=True)
class Settings:
    vault_dir: Path
    vault_name: str
    tz: ZoneInfo
    stale_days: int
    static_dir: Path | None
    fixed_today: date | None = None  # for tests and demos only
    story_bank: str = "wiki/career/career-ops-second-brain.md"
    evidence_dirs: tuple[str, ...] = ("wiki/projects/learnwithskdotdev",)

    def today(self) -> date:
        return self.fixed_today or datetime.now(self.tz).date()

    def now(self) -> datetime:
        return datetime.now(self.tz)


def load_settings() -> Settings:
    static = os.environ.get("DASHBOARD_STATIC_DIR")
    return Settings(
        vault_dir=Path(os.environ.get("VAULT_DIR", "/vault")).resolve(),
        vault_name=os.environ.get("VAULT_NAME", "life-os"),
        tz=ZoneInfo(os.environ.get("DASHBOARD_TZ", "Asia/Kolkata")),
        stale_days=int(os.environ.get("STALE_DAYS", "7")),
        static_dir=Path(static) if static else None,
        fixed_today=date.fromisoformat(os.environ["DASHBOARD_TODAY"]) if os.environ.get("DASHBOARD_TODAY") else None,
        story_bank=os.environ.get("STORY_BANK", "wiki/career/career-ops-second-brain.md"),
        evidence_dirs=tuple(p.strip() for p in os.environ.get("EVIDENCE_DIRS", "wiki/projects/learnwithskdotdev").split(",") if p.strip()),
    )
