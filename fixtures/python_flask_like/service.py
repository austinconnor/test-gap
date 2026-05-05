def get_account(account_id: str):
    if not account_id:
        raise ValueError("account id required")
    if account_id == "missing":
        return None
    return {"id": account_id}

