"""Adapter for OpenMix rule YAML compatibility (bidirectional)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from ..models import Rule, Severity

_SEVERITY_MAP: dict[str, Severity] = {
    "info": Severity.INFO,
    "low": Severity.LOW,
    "warning": Severity.MEDIUM,
    "medium": Severity.MEDIUM,
    "high": Severity.HIGH,
    "critical": Severity.CRITICAL,
}
_SEVERITY_TO_OPENMIX: dict[Severity, str] = {
    Severity.INFO: "info",
    Severity.LOW: "low",
    Severity.MEDIUM: "warning",
    Severity.HIGH: "high",
    Severity.CRITICAL: "critical",
    Severity.REGULATORY: "critical",
}


def import_openmix_rules(path: Path) -> list[Rule]:
    """Import OpenMix-style rule YAML into xenoblx Rule objects."""
    raw = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    rules_raw: list[dict[str, Any]] = raw.get("rules", raw if isinstance(raw, list) else [])
    imported: list[Rule] = []
    for entry in rules_raw:
        when = entry.get("when", entry.get("conditions", {}))
        severity_raw = str(entry.get("severity", "medium")).lower()
        imported.append(
            Rule(
                id=str(entry.get("id", entry.get("name", "openmix-imported"))),
                severity=_SEVERITY_MAP.get(severity_raw, Severity.MEDIUM),
                when=when,
                message=str(entry.get("message", entry.get("description", ""))),
                rationale=str(entry.get("rationale", entry.get("description", ""))),
                confidence=float(entry.get("confidence", 0.5)),
                source=str(entry.get("source", "openmix-import")),
                category=str(entry.get("category", "skincare")),
            )
        )
    return imported


def export_openmix_rules(rules: list[Rule]) -> str:
    """Export xenoblx rules into OpenMix-compatible YAML."""
    out: list[dict[str, Any]] = []
    for rule in rules:
        out.append(
            {
                "id": rule.id,
                "severity": _SEVERITY_TO_OPENMIX[rule.severity],
                "when": rule.when,
                "message": rule.message,
                "confidence": rule.confidence,
                "source": rule.source or "xenoblx-export",
                "category": rule.category,
            }
        )
    return yaml.safe_dump({"rules": out}, sort_keys=False, allow_unicode=True)
