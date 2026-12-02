def billing_client(payload):
    return payload["id"], payload["total_cents"]


def mobile_sdk(payload):
    amount = payload["total"]
    return payload["id"], amount["minor"], amount["currency"]
