import json
from pathlib import Path
import sys


def main(paths):
    for arg in paths:
        payload = json.loads(Path(arg).read_text(encoding="utf-8"))
        print(json.dumps({"path": arg, "id": payload["id"], "ok": True}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
