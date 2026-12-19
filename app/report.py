from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

FIELDS = ("title", "target", "summary", "weakness", "preconditions", "steps",
          "observed", "expected", "impact", "evidence", "suggested_fix")


@dataclass
class Finding:
    title: str = ""
    target: str = ""
    summary: str = ""
    weakness: str = ""
    preconditions: str = ""
    steps: str = ""
    observed: str = ""
    expected: str = ""
    impact: str = ""
    evidence: str = ""
    suggested_fix: str = ""

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Finding":
        return cls(**{key: str(data.get(key, "") or "").strip() for key in FIELDS})

    def missing_fields(self) -> list[str]:
        labels = {"target": "Affected asset / target", "steps": "Reproduction steps",
                  "observed": "Observed result", "expected": "Expected result",
                  "evidence": "Evidence"}
        return [labels[k] for k in labels if not getattr(self, k).strip()]


def markdown_draft(f: Finding) -> str:
    def value(s: str) -> str:
        return s.strip() or "Not provided."
    sections = [
        ("Summary", f.summary), ("Affected asset", f.target),
        ("Vulnerability details", f.weakness), ("Preconditions", f.preconditions),
        ("Steps to reproduce", f.steps), ("Observed result", f.observed),
        ("Expected result", f.expected), ("Security impact", f.impact),
        ("Evidence", f.evidence), ("Suggested remediation", f.suggested_fix),
    ]
    body = f"# {value(f.title)}\n\n"
    body += "".join(f"## {heading}\n{value(content)}\n\n" for heading, content in sections)
    missing = f.missing_fields()
    body += "## Information to confirm\n"
    body += "\n".join(f"- {item}" for item in missing) if missing else "- No required report fields are missing based on the supplied form."
    return body + "\n"


def validate_finding(f: Finding) -> list[str]:
    warnings = []
    if not f.title: warnings.append("Add a concise vulnerability title.")
    if not f.summary: warnings.append("Add a short summary of the security issue.")
    if not f.target: warnings.append("Identify the affected in-scope asset.")
    if not f.steps: warnings.append("Reproduction steps are missing; do not claim reproducibility until documented.")
    if not f.observed: warnings.append("The observed result is missing.")
    if not f.expected: warnings.append("The expected result is missing.")
    if not f.evidence: warnings.append("Evidence is missing. Attach or describe evidence before submission.")
    if not f.impact: warnings.append("Impact is not supplied. Avoid assigning severity until impact is established.")
    return warnings
