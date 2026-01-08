import asyncio
from storage import is_new
from markets.portal import get_new_listings

def enrich(listings):
    by_model = {}

    for item in listings:
        by_model.setdefault(item["model"], []).append(item)

    for model, items in by_model.items():
        floor_model = min(i["price"] for i in items)
        liquidity = len(items)

        for i in items:
            i["floor_model"] = floor_model
            i["liquidity"] = liquidity

    return listings

async def watch(callback, interval):
    while True:
        items = await get_new_listings()
        items = enrich(items)

        for item in items:
            if is_new(item["id"]):
                await callback(item)

        await asyncio.sleep(interval)
