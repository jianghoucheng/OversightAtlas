import csv, io

def render_csv(rows: list[dict], cols: list[str]) -> str:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=cols, extrasaction='ignore', lineterminator='\n')
    w.writeheader()
    for r in rows: w.writerow(r)
    return buf.getvalue()
