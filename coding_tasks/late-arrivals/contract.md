实现 `daily_totals(rows)`。以 `key` 而非到达日期识别凭证，整数 `revision` 最大者胜；同一修订可能原样重送。`removed` 的最新修订不计入。按赢家的业务 `day` 累加有符号整数金额，只输出仍有凭证的日期（真实合计为零应保留）。不改变输入顺序。

Use the highest revision per key, then aggregate surviving entries by the winning business date. Tombstones remove a key. Duplicate deliveries and shuffled partitions must not change the totals. Preserve a genuine zero-total day.
