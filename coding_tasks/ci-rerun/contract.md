实现 `summarize(commit, required, receipts)`，传入非空的必需分片名册与 `(commit, shard, attempt, status)` 记录。只取当前提交、每个必需分片最高整型 attempt（相同 attempt 只会重复相同状态）。任何最终 fail 优先返回 `"fail"`；都通过才 `"pass"`；缺报、skip、cancel 或未完成为 `"pending"`。抵抗乱序到达，不修改输入。

Only the latest attempt per required shard on the named commit counts, regardless of arrival order. Failure has priority, all pass is green, otherwise return pending. Other commits and optional shards do not vote.
