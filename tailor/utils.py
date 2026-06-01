"""Shared utility helpers."""

from __future__ import annotations

import json
import logging
import re
from pathlib import Path
from typing import Any

import yaml

logger = logging.getLogger(__name__)


NORMALIZE_PATTERN = re.compile(r"[^a-z0-9+#.\s]+")


def load_json(path: str | Path) -> Any:
    """Load JSON from disk with clear errors."""
    file_path = Path(path)
    try:
        return json.loads(file_path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise FileNotFoundError(f"JSON file not found: {file_path}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in {file_path}: {exc}") from exc


def load_yaml(path: str | Path) -> dict[str, Any]:
    """Load YAML config."""
    file_path = Path(path)
    try:
        content = yaml.safe_load(file_path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise FileNotFoundError(f"YAML file not found: {file_path}") from exc
    return content or {}


def normalize_text(text: str) -> str:
    """Normalize text for deterministic matching."""
    lowered = text.lower()
    stripped = NORMALIZE_PATTERN.sub(" ", lowered)
    return re.sub(r"\s+", " ", stripped).strip()


def write_json(path: str | Path, payload: Any) -> None:
    """Write JSON with stable formatting."""
    out_path = Path(path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
