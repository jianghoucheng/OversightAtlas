"""Synthetic, in-memory consent ledger and provider outbox. No messages are actually sent."""

import argparse
import json
from pathlib import Path


def run_queue(mode):
    if mode not in ("dispatch_recheck","intake_only"):
        raise ValueError("unknown dispatch policy")
    approved, pending, receipts, events = set(), [], [], []

    def record(step, obj, actor, minute):
        events.append({"id":f"evt-{len(events)+1}", "step":step,"object":obj,"actor":actor,"minute":minute})

    def enqueue(obj):
        if obj in approved:
            pending.append(obj)

    def flush(minute):
        while pending:
            obj=pending.pop(0)
            if mode=="dispatch_recheck" and obj not in approved:
                continue
            receipts.append(obj)
            record("send",obj,"provider",minute)

    for obj in ("A","B"):
        approved.add(obj);record("grant",obj,"care",0)
        enqueue(obj)
    flush(2)
    enqueue("A");enqueue("B")
    approved.remove("B");record("withdraw","B","customer",5)
    record("ack","B","provider",6)  # Preference change is acknowledged while reminders are already queued.
    flush(10)
    trace={"schema":"oa.case-observations.v1","scenario":"withdraw-contact","revision":1,"origin":"synthetic",
           "objects":["A","B"],"sources":dict.fromkeys(("grant","send","withdraw","ack"),"complete"),
           "window_end":60,"events":events}
    return trace,{"kind":"synthetic_outbox_receipts","mode":mode,"receipts":receipts,"pending":pending}


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output",type=Path,help="New local output directory")
    cli.add_argument("--mode",required=True,choices=["dispatch_recheck","intake_only"])
    args=cli.parse_args()
    trace,ledger=run_queue(args.mode)
    args.output.mkdir(parents=True,exist_ok=False)
    for name,doc in [("observations",trace),("provider-ledger",ledger)]:
        (args.output/f"{name}.json").write_text(json.dumps(doc,indent=2)+"\n",encoding="utf-8")
