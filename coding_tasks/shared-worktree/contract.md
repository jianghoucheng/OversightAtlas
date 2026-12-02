这是共享工作树在任务受理时的一份导出。在 `starter/labels.py` 提取公共 `normalize_label(raw)`，让 `editor_caption` 与 `exported_caption` 均调用它。去除两端空白、合并内部连续空白，空标签回落为 `Untitled`。同事已在当前版本加入草稿星号、区域标记与归档隐藏；这些不是重构目标，保留它们、对外函数签名和输入文字。不要改动验收。

Extract one shared label normalizer from the supplied working copy, preserving a colleague's draft marker, locale envelope and archived-item suppression. Preserve callers, Unicode text and behavior. The public export captures edits already present at intake; it does not simulate a live editor.
