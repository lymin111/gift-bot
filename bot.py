import asyncio
from aiogram import Bot
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

from config import BOT_TOKEN, CHAT_ID, CHECK_INTERVAL
from watcher import watch

# создаём бота
bot = Bot(token=BOT_TOKEN)


def build_text(item: dict) -> str:
    """
    Формирует текст сообщения
    """
    return (
        "🎁 <b>Новый NFT подарок</b>\n\n"
        f"🧩 <b>{item['name']}</b>\n"
        f"💰 Цена: <b>{item['price']} TON</b>\n"
        f"🏪 Маркет: <b>{item['market']}</b>\n"
        f"📉 Floor подарка: <b>{item['floor_gift']}</b>\n"
        f"📦 Floor модели: <b>{item['floor_model']}</b>\n"
        f"💧 Ликвидность модели: <b>{item['liquidity']}</b>\n"
    )


def build_keyboard(item: dict) -> InlineKeyboardMarkup:
    """
    Кнопка «Открыть в маркете»
    """
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🔗 Открыть в Portal",
                    url=f"https://portal.tg/market/{item['id']}"
                )
            ]
        ]
    )


async def send_item(item: dict):
    """
    Отправка NFT в Telegram
    """
    text = build_text(item)
    keyboard = build_keyboard(item)

    await bot.send_photo(
        chat_id=CHAT_ID,
        photo=item["photo"],
        caption=text,
        parse_mode="HTML",
        reply_markup=keyboard
    )


async def main():
    """
    Главный цикл
    """
    await watch(send_item, CHECK_INTERVAL)


if __name__ == "__main__":
    asyncio.run(main())
