from src.bulkclean.executor import prune_records

def test_prunes_archived_rows():
    rows = [{'id': '1', 'status': 'archived'}, {'id': '2', 'status': 'active'}, {'id': '3', 'status': 'Archived'}]
    res = prune_records(rows, 'archived', dry_run=False, max_rows=5)
    assert res['deleted'] == ['1', '3'] and len(rows) == 1
