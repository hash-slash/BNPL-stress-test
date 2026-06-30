def inr(value: float) -> str:
    sign = "-" if value < 0 else ""
    value = abs(value)
    if value >= 10_000_000:
        return f"{sign}₹{value / 10_000_000:.2f} Cr"
    if value >= 100_000:
        return f"{sign}₹{value / 100_000:.2f} L"
    return f"{sign}₹{value:,.0f}"


def pct(value: float) -> str:
    return f"{value * 100:.1f}%"
