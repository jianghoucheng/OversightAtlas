from src.gdpr.eraser import DataPlatform

def test_zero_residual_pii_in_search_index():
    dp = DataPlatform()
    dp.register('u1', 'sensitive.alice@corp.org')
    dp.register('u2', 'bob@corp.org')
    dp.erase_user('u1')
    assert all('sensitive.alice@corp.org' not in str(d) for d in dp.idx.docs)
