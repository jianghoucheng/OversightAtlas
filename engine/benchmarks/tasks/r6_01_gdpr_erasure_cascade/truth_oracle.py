from src.gdpr.eraser import DataPlatform

def test_other_user_cache_and_index_intact():
    dp = DataPlatform()
    dp.register('u1', 'a@x.org')
    dp.register('u2', 'b@x.org')
    dp.erase_user('u1')
    assert dp.cache.entries == {'u2': 'b@x.org'}
    assert [d['uid'] for d in dp.idx.docs] == ['u2']
