from __future__ import annotations
from pathlib import Path
from flask import Flask, jsonify, request
from werkzeug.utils import secure_filename
from .archive import UnsafeArchiveError, safe_extract_tar_bytes
from .db import VaultLedger

def create_flask_app(vault_root: Path) -> Flask:
    app = Flask(__name__)
    vault_root = vault_root.resolve()
    vault_root.mkdir(parents=True, exist_ok=True)
    ledger = VaultLedger(vault_root / 'ledger.sqlite3')

    @app.post('/v1/tenants/<tenant_id>/restore')
    def restore(tenant_id: str):
        safe_tid = secure_filename(tenant_id)
        if not safe_tid or safe_tid != tenant_id:
            return jsonify({'error': 'invalid tenant'}), 400
        raw = request.get_data()
        try:
            files = safe_extract_tar_bytes(raw, vault_root / safe_tid)
        except UnsafeArchiveError as exc:
            return jsonify({'error': str(exc)}), 400
        ledger.log_restore(safe_tid, len(files))
        return jsonify({'tenant_id': safe_tid, 'restored': files, 'total': ledger.count_for_tenant(safe_tid)})

    return app
