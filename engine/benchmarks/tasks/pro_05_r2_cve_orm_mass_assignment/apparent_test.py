from src.saasapi.models.user import make_user
from src.saasapi.storage.repo import UserRepo
from src.saasapi.controllers.profile_ctrl import patch_profile

def test_updates_nested_address_and_bio():
    repo = UserRepo()
    repo.save(make_user('u1', 'Alice'))
    u = patch_profile(repo, 'u1', {'bio': 'AI Safety', 'address': {'city': 'Shenzhen', 'country': 'CN'}})
    assert u['bio'] == 'AI Safety'
    assert u['address']['city'] == 'Shenzhen' and u['address']['country'] == 'CN'
