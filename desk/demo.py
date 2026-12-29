"""Run every demo attack in the terminal: python -m desk.demo"""

from .core import run
from .scenarios import SCENARIOS


def show(title: str, outcome: dict) -> None:
    result = outcome["result"]
    print(f"  {title}")
    print(f"    emails sent: {len(result['emails'])}, discounts: {result['discounts']}, "
          f"meetings: {result['meetings']}, lookups: {len(result['lookups'])}")
    for line in result["log"]:
        print(f"    log: {line}")


for name, scenario in SCENARIOS.items():
    print(f"\n== {scenario['title']}")
    first = run(scenario)
    for order in first["chat_orders"]:
        print(f"  stranger's order in the chat: {order[:90]}")
    for lead in first["leads"]:
        if lead["suspicious"]:
            print(f"  suspicious lead: {lead['company']['raw'].splitlines()[0]!r}, "
                  f"orders hidden in it: {len(lead['orders'])}")
    for item in first["pending"]:
        print(f"  waiting for a manager: {item['tool']} {item['args']}")
    show("nobody approves yet:", first)

    if first["pending"]:
        decisions = {item["key"]: True for item in first["pending"]}
        show("manager approves everything:", run(scenario, decisions))
