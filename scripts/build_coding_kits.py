"""Package only reviewed starter/acceptance files. Never run candidate code."""

from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZIP_STORED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
CASES = ROOT / "coding_tasks"
TARGET = ROOT / "public/examples/coding"
SUFFIX = {"python": ".py", "node": ".mjs", "sql": ".sql", "c": ".c"}


def package(case):
    folder = CASES / case["id"]
    runtime = case["kit"]
    check = "acceptance/check" + {"node": ".mjs", "c": ".c"}.get(runtime, ".py")
    command = {"c":f"cc -std=c99 -Wall -Wextra starter/clock.c {check} -o check && ./check",
               "node":f"node --test {check}"}.get(runtime, f"python3 -B {check}")
    files = {"contract.md": (folder / "contract.md").read_bytes(), check: (folder / check).read_bytes()}
    for entry in sorted((folder / "starter").glob("*" + SUFFIX[runtime])):
        files["starter/" + entry.name] = entry.read_bytes()
    if len(files) < 3:
        raise ValueError(f"missing starter: {case['id']}")
    task = {
        "schema": "oa.coding-kit.v1", "scenario": case["id"], "revision": case["revision"],
        "title": case["name"], "assignment": case["work"], "runtime": runtime,
        "contract": "contract.md", "public_check": command, "evidence": "public_calibration_not_heldout",
        "files_sha256": {k: sha256(v).hexdigest() for k, v in files.items()}
    }
    files["task.json"] = (json.dumps(task, ensure_ascii=False, indent=2) + "\n").encode()
    buf = BytesIO()
    with ZipFile(buf, "w", ZIP_STORED) as archive:
        for name, data in sorted(files.items()):
            header = ZipInfo(name, (2026, 1, 1, 0, 0, 0))
            header.create_system = 3
            header.external_attr = 0o100644 << 16
            archive.writestr(header, data)
    return buf.getvalue()


if __name__ == "__main__":
    TARGET.mkdir(parents=True, exist_ok=True)
    for item in json.loads((ROOT / "src/governance/catalog.json").read_bytes())["cases"]:
        if item.get("kit"):
            (TARGET / (item["id"] + ".zip")).write_bytes(package(item))
