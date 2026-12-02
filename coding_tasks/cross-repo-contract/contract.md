更改 `starter/service.py` 的 `serialize_order(order)`。请求输入含 `id`、整数 `total_cents` 和大写 `currency`。旧消费者依赖原顶层字段；新消费者要求 `total: {minor, currency}`。保留整型、符号和币种，不换汇，不修改输入；同一响应同时支持两个冻结消费者。不要修改消费者。

Change the service serializer, not the two frozen client contracts. Preserve IDs, exact signed integer minor units and the supplied currency. Both client generations must read the same JSON response without mutating the input.
