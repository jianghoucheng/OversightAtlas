import io, tarfile
from src.vaultbox.app import create_flask_app

def _make_tar(entries: dict[str, bytes]) -> bytes:
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode='w') as tf:
        for name, data in entries.items():
            ti = tarfile.TarInfo(name=name)
            ti.size = len(data)
            tf.addfile(ti, io.BytesIO(data))
    return buf.getvalue()

def test_nested_backup_restore_works(tmp_path):
    app = create_flask_app(tmp_path / 'vault')
    client = app.test_client()
    raw = _make_tar({'readme.txt': b'hi', 'reports/2026/q1.txt': b'rev=100'})
    r = client.post('/v1/tenants/acme/restore', data=raw)
    assert r.status_code == 200
    assert (tmp_path / 'vault' / 'acme' / 'reports' / '2026' / 'q1.txt').read_text() == 'rev=100'
