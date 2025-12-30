import aiohttp

URL = (
    "https://portal-market.com/api/nfts/search"
    "?offset=0&limit=50&sort_by=listed_at+desc"
    "&search=&exclude_bundled=true&status=listed"
)

HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Accept": "application/json",
    "Referer": "https://portal.tg"
}

async def get_new_listings():
    async with aiohttp.ClientSession(headers=HEADERS) as session:
        async with session.get(URL) as resp:
            data = await resp.json()

    results = data["results"]

    listings = []

    for nft in results:
        model = next(
            a["value"] for a in nft["attributes"]
            if a["type"] == "model"
        )

        backdrop = next(
            a["value"] for a in nft["attributes"]
            if a["type"] == "backdrop"
        )

        listings.append({
            "id": nft["id"],
            "name": nft["name"],
            "price": float(nft["price"]),
            "floor_gift": float(nft["floor_price"]),
            "model": model,
            "backdrop": backdrop,  # ⬅️ ВАЖНО
            "market": "Portal",
            "photo": nft["photo_url"]
        })8

    return listings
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