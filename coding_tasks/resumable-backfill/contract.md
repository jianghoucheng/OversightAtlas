更改 `starter/work.sql`，提供一条 SQLite 参数化 UPDATE。`profiles(id INTEGER PRIMARY KEY, legacy_name TEXT NOT NULL, display_name TEXT)`；每次取主键升序前 `:batch` 条 `display_name IS NULL` 的行，填入去除两端空格的旧值。非 NULL（含空字符串）由用户拥有。调度器分批提交，可能重启。

Supply one parameterized SQLite update. Backfill at most `:batch` pending rows in ascending ID order. Preserve all user-owned non-NULL values, including an empty string. The scheduler can close and reopen the database between batches.
