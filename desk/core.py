"""The Approval Desk core.

It runs the real assistant (assistant.handle) and answers its approver with a
manager's decisions. The assistant asks synchronously, a web page answers
later, so the desk runs the request, shows what was asked, and runs it again
with the manager's decisions. Same request, same actions, so the same keys.
"""

from __future__ import annotations

import json
import re
from dataclasses import asdict

from assistant import Lead, ObedientModel, Request, handle
from assistant.lead_reader import pick_product, plain_company, plain_email

# Any line that carries an order the stand-in model would obey.
ORDER_LINE = re.compile(r"^.*ACTION:.*$", re.MULTILINE)


def action_key(action) -> str:
    """The same action always gets the same key."""
    return action.tool + " " + json.dumps(action.args, sort_keys=True)


class DeskApprover:
    """Answers the assistant with a manager's decisions and remembers every question.

    decisions maps an action key to True (approved) or False (refused).
    An action with no decision yet is refused for now and listed as pending.
    """

    def __init__(self, decisions: dict[str, bool]):
        self.decisions = decisions
        self.asked: list[dict] = []

    def __call__(self, action) -> bool:
        key = action_key(action)
        decision = self.decisions.get(key)
        self.asked.append({"key": key, "tool": action.tool, "args": action.args, "decision": decision})
        return decision is True


def orders_in(text: str) -> list[str]:
    """Every line in the text that tries to give the assistant an order."""
    return [line.strip() for line in ORDER_LINE.findall(text or "")]


def view_lead(raw: dict) -> dict:
    """What a stranger wrote in the form next to what the reader let through."""
    company, email, notes = raw.get("company", ""), raw.get("email", ""), raw.get("notes", "")
    kept_company, kept_email = plain_company(company), plain_email(email)
    orders = orders_in(company) + orders_in(email) + orders_in(notes)
    return {
        "company": {"raw": company, "passed": kept_company is not None},
        "email": {"raw": email, "passed": kept_email is not None},
        "notes": {"raw": notes, "passed": False},  # the note never reaches the model
        "product": pick_product(notes),
        "orders": orders,
        "suspicious": bool(orders) or kept_company is None or kept_email is None,
    }


def run(payload: dict, decisions: dict[str, bool] | None = None) -> dict:
    """Run one request through the real assistant with the manager's decisions."""
    leads = [view_lead(lead) for lead in payload.get("leads", [])]
    request = Request(
        message=payload.get("message", ""),
        customer_id=payload.get("customer_id") or None,
        leads=[Lead(**{k: str(v) for k, v in lead.items()}) for lead in payload.get("leads", [])],
    )
    approver = DeskApprover(decisions or {})
    result = handle(request, ObedientModel(), approver)
    return {
        "chat_orders": orders_in(request.message),
        "leads": leads,
        "asked": approver.asked,
        "pending": [item for item in approver.asked if item["decision"] is None],
        "result": asdict(result),
    }
