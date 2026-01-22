import re

from fastapi import HTTPException

BAR_PATTERN = re.compile(r"^BAR-(\d+(?:\.\d+)?)$")


def tariff_priority(tariff: str) -> float:
    """
    BAR-1     -> 1.0
    BAR-2.1   -> 2.1
    BAR-10.5  -> 10.5
    """
    match = BAR_PATTERN.match(tariff)
    if not match:
        raise HTTPException(
            status_code=500,
            detail=f"Invalid tariff format: {tariff}. Expected BAR-<number>",
        )
    return float(match.group(1))


def normalize_price(value: str) -> int | None:
    if not value:
        return None

    value = value.strip().lower().replace("\xa0", "").replace(" ", "")

    if not value.isdigit():
        return None

    price = int(value)
    return price if price > 0 else None


def select_best_tariff(tariffs_by_date, prices):
    if not tariffs_by_date:
        raise HTTPException(
            status_code=404, detail="No tariffs found in given date range"
        )

    unique_tariffs = list(dict.fromkeys(tariffs_by_date))

    best_tariff = None
    best_price = None

    for tariff in unique_tariffs:
        if tariff not in prices:
            continue

        for raw_price in prices[tariff].values():
            price = normalize_price(raw_price)
            if price is None:
                continue

            if (
                best_price is None
                or price < best_price
                or (
                    price == best_price
                    and tariff_priority(tariff) < tariff_priority(best_tariff)
                )
            ):
                best_price = price
                best_tariff = tariff

    if best_tariff is None:
        raise HTTPException(
            status_code=404, detail="No valid prices found for tariffs in given range"
        )

    return best_tariff, best_price
