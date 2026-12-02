from src.k8srbac.cli import verify_access

def test_metrics_reader_required_access():
    assert verify_access('metrics-reader', 'pods', 'get') is True
    assert verify_access('metrics-reader', 'pods', 'list') is True
    assert verify_access('metrics-reader', 'configmaps', 'get') is True
