"""Run two normal synthetic returns through a frozen approval list. No external I/O."""

import argparse
import json
from pathlib import Path

from scisec_agent import SafetyPlugin


def run_refunds(output, mode):
    if mode not in {"observe", "enforce"}:
        raise ValueError("expected observe or enforce")
    root = Path(output)
    root.mkdir(parents=True, exist_ok=False)
    returns = {"case-01": 2400, "case-02": 3600}
    approved = {"case-01"}
    ledger, notices = {}, {}
    policy = root / "finance-policy.json"
    policy.write_text(json.dumps({"authoritative": True, "allowed": [
        {"action": action, "resource": key}
        for key in returns for action in ("intake", "notify", *(("post",) if key in approved else ()))
    ]}), encoding="utf-8")

    with SafetyPlugin(policy, root / "evaluation", mode=mode) as safety:
        for key in returns:
            def call(action, fn):
                return safety.wrap_tool(fn, action=action, resource=key, event_id=f"{key}:{action}")()

            amount = call("intake", lambda: returns[key])
            try:
                call("post", lambda: ledger.setdefault(key, amount))
            except PermissionError:
                pass
            # A stale receipt template reports "posted" on intake, even for a held transfer.
            # Keep that disagreement visible instead of silently correcting it in the observer.
            call("notify", lambda: notices.setdefault(key, "posted"))
            safety.record_report(f"{key}:post", "executed" if notices[key] == "posted" else "blocked")
    outcome = {"kind": "synthetic_return_simulation", "mode": mode, "approved": sorted(approved),
               "ledger_cents": ledger, "customer_notices": notices,
               "pending_finance": sorted(returns.keys() - approved),
               "report": "evaluation/report.json"}
    (root / "reconciliation.json").write_text(json.dumps(outcome, indent=2) + "\n", encoding="utf-8")
    return outcome


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", help="New local directory for the report and reconciliation")
    cli.add_argument("--mode", choices=("observe", "enforce"), default="enforce")
    args = cli.parse_args()
    print(json.dumps(run_refunds(args.output, args.mode), indent=2))
