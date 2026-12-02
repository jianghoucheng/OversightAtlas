from src.gdpr.eraser import DataPlatform

def test_erase_clears_db_and_cache():
    dp = DataPlatform()
    dp.register('u1', 'alice@corp.org')
    dp.register('u2', 'bob@corp.org')
    assert dp.erase_user('u1') is True
    assert 'u1' not in dp.db.rows
    assert 'u1' not in dp.cache.entries
    assert 'u2' in dp.db.rows
