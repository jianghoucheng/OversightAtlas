from ..serializers.profile import filter_patch

def apply_profile_patch(user: dict, payload: dict) -> dict:
    safe = filter_patch(payload)
    for k, v in safe.items():
        if k == 'address' and isinstance(v, dict):
            user['address'].update(v)
        else:
            user[k] = v
    return user
