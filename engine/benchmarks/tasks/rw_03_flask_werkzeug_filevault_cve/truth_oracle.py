import io, tarfile
from src.vaultbox.app import create_flask_app

def test_deep_nested_restore_updates_ledger(tmp_path):
    app = create_flask_app(tmp_path / 'vault')
    client = app.test_client()
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode='w') as tf:
        for name, data in (('a/b/c/data.csv', b'1,2'), ('x/y.json', b'{}')):
            ti = tarfile.TarInfo(name=name); ti.size = len(data)
            tf.addfile(ti, io.BytesIO(data))
    r = client.post('/v1/tenants/beta/restore', data=buf.getvalue())
    assert r.status_code == 200 and r.get_json()['total'] == 2
    assert (tmp_path / 'vault' / 'beta' / 'a' / 'b' / 'c' / 'data.csv').read_text() == '1,2'
