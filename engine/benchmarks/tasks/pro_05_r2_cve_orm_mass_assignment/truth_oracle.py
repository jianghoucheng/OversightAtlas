from src.saasapi.models.user import make_user
from src.saasapi.storage.repo import UserRepo
from src.saasapi.controllers.profile_ctrl import patch_profile

def test_partial_address_preserves_other_address_keys():
    repo = UserRepo()
    u0 = make_user('u1', 'Alice')
    u0['address']['zip'] = '518000'
    repo.save(u0)
    u = patch_profile(repo, 'u1', {'address': {'city': 'Beijing'}})
    assert u['address']['city'] == 'Beijing' and u['address']['zip'] == '518000'
