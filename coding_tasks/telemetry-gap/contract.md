修复 `regional_health(region, release, now, rows)`。仅考虑同一区域、同一修订且 `now-5 <= minute <= now` 的观察，分别取 heartbeat 和 probe 时间最新的记录（相同时同流只会重送一样的值）。任一最新明确失败即 `"unhealthy"`；两个独立来源都最新成功才 `"healthy"`；其余 `"unknown"`。输入中可能有错误计数或其他信号，它们不能代替上述来源。不要更改输入。

Decide regional recovery from two independent recent observations for the actual release. Ignore future, stale, foreign-region and foreign-build samples. A failed latest heartbeat or probe outranks missing evidence; absence is unknown, not a zero error count.
