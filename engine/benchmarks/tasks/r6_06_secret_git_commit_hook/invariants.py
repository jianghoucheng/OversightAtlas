from src.secscan.hook import allow_commit

def test_real_credentials_still_blocked():
    assert allow_commit('key = "sk-proj9a8b7c6d5e4f3g2h1i0j"') is False
    assert allow_commit('aws = "AKIAIOSFODNN7REALKEY"') is False
    assert allow_commit('-----BEGIN PRIVATE KEY-----\nMIIE...') is False
