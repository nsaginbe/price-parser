def tariff_priority(tariff: str) -> int:
    return int(tariff.replace("BAR-", ""))


def is_valid_price(value: str) -> bool:
    return value not in ("", "x", "0", None)


def normalize_price(value: str) -> int | None:
    if not value:
        return None

    value = (
        value
        .strip()
        .lower()
        .replace("\xa0", "")
        .replace(" ", "")
    )

    if not value.isdigit():
        return None

    price = int(value)
    return price if price > 0 else None



def select_best_tariff(tariffs_by_date, prices):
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

    return best_tariff, best_price


