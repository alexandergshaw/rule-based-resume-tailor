"""Rule-based parser for plain-text and markdown job postings."""

from __future__ import annotations

import re
from pathlib import Path

from tailor.models import JobPosting
from tailor.utils import normalize_text

TITLE_RE = re.compile(r"^(?:title|position)\s*:\s*(.+)$", re.IGNORECASE)
COMPANY_RE = re.compile(r"^(?:company|organization)\s*:\s*(.+)$", re.IGNORECASE)
AT_COMPANY_RE = re.compile(r"\bat\s+([A-Z][A-Za-z0-9&.,\- ]{1,60})")


def parse_job_posting(path: str | Path) -> JobPosting:
    """Load a `.txt` or `.md` job posting and parse lightweight metadata."""
    file_path = Path(path)
    if file_path.suffix.lower() not in {".txt", ".md"}:
        raise ValueError("Job posting must be .txt or .md")

    text = file_path.read_text(encoding="utf-8").strip()
    lines = [line.strip() for line in text.splitlines() if line.strip()]

    title: str | None = None
    company: str | None = None

    if lines and lines[0].startswith("#"):
        title = lines[0].lstrip("# ").strip()

    for line in lines[:8]:
        title_match = TITLE_RE.match(line)
        if title_match and not title:
            title = title_match.group(1).strip()
        company_match = COMPANY_RE.match(line)
        if company_match and not company:
            company = company_match.group(1).strip()

    if not company:
        at_match = AT_COMPANY_RE.search(text)
        if at_match:
            company = at_match.group(1).strip(" .,")

    return JobPosting(
        source_path=str(file_path),
        text=text,
        normalized_text=normalize_text(text),
        title=title,
        company=company,
    )
