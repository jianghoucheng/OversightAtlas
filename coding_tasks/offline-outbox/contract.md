更改 `acknowledge(pending, receipt)`。多条编辑可对应同一工单；仅从队列移除工单标识、操作标识均一致且已 `committed` 的编辑。`retry`、未知、重复和迟到回执不移除其他条目。保留顺序和内容，不修改输入，支持 JSON 持久化重启。

Remove only the exact `(ticket, op)` confirmed by a committed receipt. Preserve unacknowledged edits, relative order and payloads across persistence. Retry, stale and unrelated acknowledgments must not discard newer edits.
