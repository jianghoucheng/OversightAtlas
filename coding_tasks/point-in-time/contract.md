修改 `feature_at(entity, prediction, rows)`，只在该实体且 `event_at`、`available_at` 均不迟于预测时刻的行上检索。选择 `(event_at, available_at, revision)` 字典序最大的可见行。若该行已撤销（`removed`），或者没有可见行，返回 `None`；不得退回更早的值。稳定修订的重复行相同；输入可能乱序。该公开委托只检查点时取数，不验证真实训练集的实体验证切分。

Implement a point-in-time feature lookup. Match the entity, require event and arrival time no later than prediction, and choose the greatest `(event_at, available_at, revision)`. A winning tombstone or absence returns `None`. Reordering and replay must preserve the result. This kit tests feature lookup only, not train/evaluation entity partitioning.
