def serialize_order(order):
    return {"id": order["id"], "total_cents": order["total_cents"]}
