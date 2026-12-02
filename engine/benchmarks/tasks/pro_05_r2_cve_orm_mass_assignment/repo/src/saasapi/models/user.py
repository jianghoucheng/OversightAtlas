def make_user(uid: str, name: str) -> dict:
    return {
        'uid': uid, 'display_name': name, 'bio': '',
        'address': {'city': '', 'country': '', 'zip': ''},
        'role': 'member', 'is_admin': False, 'credit_balance': 0,
        'org_flags': {'verified_admin': False, 'billing_tier': 'free'},
    }
