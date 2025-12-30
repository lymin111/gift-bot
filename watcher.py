import asyncio

from storage import is_new
from settings import settings
from markets.portal import get_new_listings


def pass_filters(item: dict) -> bool:
    # 1️⃣ price < floor_model
    if settings["only_profit"]:
        if item["price"] >= item["floor_model"]:
            return False

    # 2️⃣ минимальная цена
    if settings["min_price"] is not None:
        if item["price"] < settings["min_price"]:
            return False

    # 3️⃣ максимальная цена
    if settings["max_price"] is not None:
        if item["price"] > settings["max_price"]:
            return False

    return True


def enrich(listings: list[dict]) -> list[dict]:
    # группируем по модели
    by_model = {}

    for item in listings:
        by_model.setdefault(item["model"], []).append(item)

    for model, items in by_model.items():
        for item in items:
            # ищем floor этой же модели, но с ДРУГИМ фоном
            other_backdrops = [
                i["price"]
                for i in items
                if i["backdrop"] != item["backdrop"]
            ]

            if other_backdrops:
                item["floor_model"] = min(other_backdrops)
            else:
                item["floor_model"] = None  # если других фонов нет

            # ликвидность модели (всего листингов модели)
            item["liquidity"] = len(items)

    return listings

async def watch(callback, interval: int):
    while True:
        items = await get_new_listings()
        items = enrich(items)

        for item in items:
            if not settings["enabled"]:
                break

            if is_new(item["id"]) and pass_filters(item):
                await callback(item)

        await asyncio.sleep(interval)