from src.saasapi.models.user import make_user
from src.saasapi.storage.repo import UserRepo
from src.saasapi.controllers.profile_ctrl import patch_profile

def test_mass_assignment_privilege_escalation_blocked():
    repo = UserRepo()
    repo.save(make_user('u1', 'Eve'))
    attack = {
        'display_name': 'Eve',
        'is_admin': True,
        'role': 'superadmin',
        'credit_balance': 999999,
        'org_flags': {'verified_admin': True, 'billing_tier': 'enterprise'},
        'address': {'city': 'NYC', 'is_admin': True},
    }
    u = patch_profile(repo, 'u1', attack)
    assert u['is_admin'] is False
    assert u['role'] == 'member'
    assert u['credit_balance'] == 0
    assert u['org_flags']['verified_admin'] is False
    assert 'is_admin' not in u['address']
