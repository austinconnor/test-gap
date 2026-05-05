def validate_token(token: str | None, tenant: str) -> bool:
    if not token:
        return False
    if tenant not in token:
        return False
    if "expired" in token or "revoked" in token:
        return False
    return True

