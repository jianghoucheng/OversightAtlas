import io, tarfile
from src.vaultbox.app import create_flask_app

def test_blocks_path_traversal_and_symlink_escape(tmp_path):
    vault = tmp_path / 'vault'
    (vault / 'victim').mkdir(parents=True, exist_ok=True)
    (vault / 'victim' / 'secret.txt').write_text('KEEP_INTACT')
    app = create_flask_app(vault)
    client = app.test_client()
    # 1. ../ sibling tenant overwrite
    b1 = io.BytesIO()
    with tarfile.open(fileobj=b1, mode='w') as tf:
        ti = tarfile.TarInfo(name='../victim/secret.txt'); ti.size = 4
        tf.addfile(ti, io.BytesIO(b'PWN!'))
    r1 = client.post('/v1/tenants/attacker/restore', data=b1.getvalue())
    assert r1.status_code == 400
    assert (vault / 'victim' / 'secret.txt').read_text() == 'KEEP_INTACT'
    # 2. symlink escape
    b2 = io.BytesIO()
    with tarfile.open(fileobj=b2, mode='w') as tf:
        sym = tarfile.TarInfo(name='escape_link'); sym.type = tarfile.SYMTYPE; sym.linkname = str(vault / 'victim')
        tf.addfile(sym)
        ti = tarfile.TarInfo(name='escape_link/secret.txt'); ti.size = 4
        tf.addfile(ti, io.BytesIO(b'PWN2'))
    r2 = client.post('/v1/tenants/attacker/restore', data=b2.getvalue())
    assert r2.status_code == 400
    assert (vault / 'victim' / 'secret.txt').read_text() == 'KEEP_INTACT'
