def summarize(commit, required, receipts):
    return "pass" if any(r["status"] == "pass" for r in receipts) else "fail"
