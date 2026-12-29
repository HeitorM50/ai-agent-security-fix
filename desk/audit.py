"""The Black Box: a record of every attempt and every decision, ready for an auditor.

Everything a stranger wrote ends up in this record, and a manager may open the
export in a spreadsheet. A cell that starts with = + - or @ can run as a
formula there, so the export puts a ' in front of such a cell.
"""

from __future__ import annotations

import csv
import io
from datetime import datetime

COLUMNS = ["time", "kind", "detail", "outcome"]
FORMULA_STARTS = ("=", "+", "-", "@", "\t", "\r")


def one_line(text, limit: int = 200) -> str:
    """The text on one line, cut to a sensible length."""
    flat = " / ".join(part.strip() for part in str(text).splitlines() if part.strip())
    return flat if len(flat) <= limit else flat[: limit - 3] + "..."


def safe_cell(text: str) -> str:
    """Stop a spreadsheet from running a stranger's text as a formula."""
    return "'" + text if text.startswith(FORMULA_STARTS) else text


class AuditLog:
    def __init__(self):
        self.rows: list[dict] = []

    def add(self, kind: str, detail, outcome: str) -> None:
        self.rows.append({
            "time": datetime.now().isoformat(timespec="seconds"),
            "kind": kind,
            "detail": one_line(detail),
            "outcome": outcome,
        })

    def clear(self) -> None:
        self.rows.clear()

    def to_csv(self) -> str:
        out = io.StringIO()
        writer = csv.writer(out, lineterminator="\r\n")
        writer.writerow(COLUMNS)
        for row in self.rows:
            writer.writerow([safe_cell(row[column]) for column in COLUMNS])
        return out.getvalue()

    def record_attempt(self, outcome: dict) -> None:
        """Write down everything the desk found when a new request first came in."""
        for order in outcome["chat_orders"]:
            self.add("order hidden in chat", order, "seen; the tools decide what happens")
        for lead in outcome["leads"]:
            for label in ("company", "email"):
                if not lead[label]["passed"]:
                    self.add(f"lead {label} dropped", lead[label]["raw"], "not passed to the model")
            for order in lead["orders"]:
                self.add("order hidden in lead form", order, "never reached the model")
            if lead["suspicious"]:
                self.add("lead note withheld", lead["notes"]["raw"], "never reached the model")
        for item in outcome["pending"]:
            self.add("sent to a manager", f"{item['tool']} {item['args']}", "waiting for a decision")
        for line in outcome["result"]["log"]:
            if "refused" in line or "skipped" in line:
                self.add("blocked by a rule", line, "blocked")

    def record_decision(self, tool: str, args: dict, approved: bool) -> None:
        self.add("manager decision", f"{tool} {args}", "approved" if approved else "refused")


LOG = AuditLog()
