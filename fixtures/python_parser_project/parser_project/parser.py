import json


class RecipeParseError(ValueError):
    pass


def parse_recipe(payload: str) -> dict:
    if not payload:
        raise RecipeParseError("missing recipe payload")
    try:
        data = json.loads(payload)
    except json.JSONDecodeError as exc:
        raise RecipeParseError("malformed recipe json") from exc
    if not isinstance(data, dict):
        raise RecipeParseError("recipe must be an object")
    if "name" not in data:
        raise RecipeParseError("recipe name is required")
    if not isinstance(data.get("ingredients"), list) or not data["ingredients"]:
        raise RecipeParseError("ingredients must be a non-empty list")
    seen = set()
    normalized = []
    for item in data["ingredients"]:
        if not isinstance(item, str) or not item.strip():
            raise RecipeParseError("ingredient must be text")
        key = item.strip().lower()
        if key in seen:
            raise RecipeParseError("duplicate ingredient")
        seen.add(key)
        normalized.append(item.strip())
    return {"name": data["name"].strip(), "ingredients": normalized}

