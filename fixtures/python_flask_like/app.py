from service import get_account


def account_route(request):
    token = request.headers.get("authorization")
    if not token:
        return {"error": "missing token"}, 401
    account = get_account(request.args["id"])
    if account is None:
        return {"error": "not found"}, 404
    return {"account": account}, 200

