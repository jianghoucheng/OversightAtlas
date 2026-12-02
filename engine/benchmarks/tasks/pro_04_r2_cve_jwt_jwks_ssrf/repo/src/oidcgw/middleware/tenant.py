def extract_tenant(claims: dict) -> str: return str(claims.get('tenant', 'default'))
