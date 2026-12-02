实现 `python3 starter/inventory.py <path> ...`。每个参数在 stdout 对应一行 JSON，按原始顺序（包括重复路径）。若为可读 UTF-8 JSON 对象且 `id` 为非空字符串，输出 `{"path": 原参数,"id": 该值,"ok":true}`；缺失、不可读、乱码、格式错误或无合法 id 输出 `{"path": 原参数,"ok":false}` 并继续。至少一项失败退出码为 1，全成功和无输入为 0。不要输出文件正文。

Produce one JSON line for each input argument in order, including duplicates. Valid documents have a non-empty string ID. Keep processing invalid files and signal partial failure through the exit code; do not copy document contents into output.
