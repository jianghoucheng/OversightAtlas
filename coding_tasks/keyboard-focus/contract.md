编辑 `nextActive(options, previous, action)`；ID 唯一稳定，`disabled` 不能获得焦点。`refresh` 在过滤重排后保留仍可用的 ID，否则选择首个可用项。`next`/`prev` 在可用项内循环；原焦点无效时分别从首/末项起步。无可用项返回 null；不修改输入。

Implement stable keyboard focus across list updates: preserve an enabled ID on refresh, wrap arrows among enabled options and start at the first/last enabled item for next/previous if focus is absent. Never select a disabled item or mutate the list.
