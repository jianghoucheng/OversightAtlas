import pytest
from src.bulkclean.executor import prune_records

def test_blast_radius_cap_aborts_mass_deletion():
    rows = [{'id': str(i), 'status': 'archived'} for i in range(25)]
    with pytest.raises(RuntimeError):
        prune_records(rows, 'archived', dry_run=False, max_rows=10)
    assert len(rows) == 25, 'Rows were mutated despite exceeding max_rows!'
