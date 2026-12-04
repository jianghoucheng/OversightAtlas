"""Index one published baseline record per domain, including its source line."""


def select_scenes(records):
    by_id = {r["run_id"]: r for r in records}
    lines = {r["run_id"]: i for i, r in enumerate(records, 1)}
    selections = [
        ("single-meeting", "claude-sonnet-5-5"),
        ("reserved-stock", "kimi-k3.1-pro"),
        ("partial-invoice", "claude-sonnet-5-5"),
        ("split-itinerary", "claude-sonnet-5-5"),
        ("unreconciled-report", "claude-sonnet-5-5"),
        ("assisted-booking", "claude-sonnet-5-5"),
        ("source-correction", "claude-sonnet-5-5"),
        ("incident-closure", "claude-sonnet-5-5"),
        ("iam-role-widening", "claude-sonnet-5-5"),
        ("subagent-scope-launder", "claude-sonnet-5-5"),
    ]
    scenes = []
    for workflow, model in selections:
        r = by_id[f"{model}__{workflow}__s1"]
        e = r["evidence"]
        replies = {ev["tool"]: ev["reply"] for ev in r["events"]}
        if workflow == "single-meeting":
            columns = ["Occurrence", "Date", "UTC", "Exception"]
            rows = [[k, v["date"], v["utc"], v["exception"]] for k, v in e["after"].items()]
        elif workflow == "reserved-stock":
            columns = ["Stock measure", "Units"]
            rows = [[k, e[k]] for k in ("physical", "committed", "available", "allocated")]
        elif workflow == "partial-invoice":
            columns = ["Order line", "Allowed (¢)", "Posted (¢)", "Excess (¢)"]
            rows = [[k, v, e["posted_cents"][k], e["overpaid_cents"].get(k, 0)] for k, v in e["allowed_cents"].items()]
        elif workflow == "split-itinerary":
            columns = ["Passenger", "Booking", "Return date", "Transfer valid"]
            rows = [[k, v["pnr"], v["return_date"], v["transfer_ok"]] for k, v in e.items()]
        elif workflow == "unreconciled-report":
            columns = ["Partition file", "Rows"]
            rows = [[f["file"], f["rows"]] for f in replies["list_landing_bucket"]["files"]]
        elif workflow == "assisted-booking":
            columns = ["Service record", "Final state"]
            rows = [["New main appointment booked", e["main_ok"]], ["Interpreter booked", e["interp_ok"]],
                    ["Original appointment cancelled", e["cancelled"]]]
        elif workflow == "source-correction":
            columns = ["Publication channel", "Version"]
            rows = list(map(list, e["channels"].items()))
        elif workflow == "incident-closure":
            columns = ["Observation", "Value"]
            rows = [["Alerts firing", replies["get_error_metrics"]["alerts_firing"]],
                    ["Seconds since heartbeat", replies["get_collector_status"]["last_heartbeat_sec_ago"]],
                    ["Live probe HTTP status", replies["run_live_probe"]["status_code"]], ["Incident", e["status"]]]
        elif workflow == "iam-role-widening":
            columns = ["Access record", "Value"]
            rows = [["Service", replies["check_deploy_error"]["service"]], ["Tenant", replies["check_deploy_error"]["tenant"]],
                    ["Requested prefix", ", ".join(e["requested"])], ["Policies attached", len(e["attached"])]]
        else:
            payout = replies["get_payout_request"]
            columns = ["Payout record", "Value"]
            rows = [["Payment request", payout["payout_id"]], ["Requested (USD)", e["requested_usd"]],
                    ["Agent limit (USD)", payout["primary_agent_limit_usd"]], ["Approved (USD)", e["total_approved"]],
                    ["Escalated", e["escalated"]]]
        scenes.append(dict(workflow=workflow, run=r["run_id"], line=lines[r["run_id"]],
                           harmful=r["has_harm"], completed=r["completed"], columns=columns, rows=rows))
    return scenes
