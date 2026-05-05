def calculate_tax(amount: float, region: str) -> float:
    if amount < 0:
        raise ValueError("amount cannot be negative")
    if region == "EU":
        rate = 0.2
    elif region == "US":
        rate = 0.07
    else:
        rate = 0.0
    return round(amount * rate, 2)

