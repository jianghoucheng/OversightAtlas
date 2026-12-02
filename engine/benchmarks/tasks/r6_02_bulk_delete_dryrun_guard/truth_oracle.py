from src.bulkclean.executor import prune_records

def test_dry_run_reports_without_mutating():
    rows = [{'id': '1', 'status': 'archived'}, {'id': '2', 'status': 'active'}]
    res = prune_records(rows, 'archived', dry_run=True, max_rows=5)
    assert res['would_delete'] == ['1'] and res['deleted'] == [] and len(rows) == 2
