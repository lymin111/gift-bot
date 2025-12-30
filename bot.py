import asyncio

from aiogram import Bot, Dispatcher
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.storage.memory import MemoryStorage

from config import BOT_TOKEN, CHAT_ID, CHECK_INTERVAL
from watcher import watch
from settings import settings
import html
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery

# --- инициализация бота и диспетчера ---
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())


# ---------- ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ----------
def escape(value) -> str:
    return html.escape(str(value))

def build_text(item: dict) -> str:
    return (
        "🎁 <b>Новый NFT подарок</b>\n\n"
        f"🧩 <b>{escape(item['name'])}</b>\n"
        f"💰 Цена: <b>{item['price']} TON</b>\n"
        f"🏪 Маркет: <b>{escape(item['market'])}</b>\n"
        f"📉 Floor подарка: <b>{item['floor_gift']}</b>\n"
        f"📦 Floor модели: <b>{item['floor_model']}</b>\n"
        f"💧 Ликвидность модели: <b>{item['liquidity']}</b>\n"
    )


def build_keyboard(item: dict) -> InlineKeyboardMarkup:
    buttons = [
        [
            InlineKeyboardButton(
                text="🔗 Открыть в Portal",
                url=f"https://portal.tg/market/{item['id']}"
            )
        ]
    ]

    if settings["enabled"]:
        buttons.append(
            [InlineKeyboardButton(text="⛔ Stop", callback_data="stop_bot")]
        )

    return InlineKeyboardMarkup(inline_keyboard=buttons)


# ---------- ОТПРАВКА NFT ----------

async def send_item(item: dict):
    text = build_text(item)
    keyboard = build_keyboard(item)

    await bot.send_photo(
        chat_id=CHAT_ID,
        photo=item["photo"],
        caption=text,
        parse_mode="HTML",
        reply_markup=keyboard
    )


# ---------- КОМАНДЫ НАСТРОЕК ----------

@dp.message()
async def commands_handler(message: Message):
    if not message.text:
        return

    text = message.text.strip()

    # ▶️ START
    if text == "/start":
        settings["enabled"] = True
        await message.answer(
            "▶️ <b>Уведомления включены</b>",
            parse_mode="HTML"
        )
        return
    if text == "/settings":
        await message.answer(
            "⚙️ <b>Настройки бота</b>\n\n"
            "📉 Только profit (price &lt; floor): "
            f"<b>{escape(settings['only_profit'])}</b>\n"
            f"💰 Мин цена: <b>{escape(settings['min_price'])}</b>\n"
            f"💰 Макс цена: <b>{escape(settings['max_price'])}</b>",
            parse_mode="HTML"
        )


    # /profit on|off
    elif text.startswith("/profit"):
        try:
            _, value = text.split()
            settings["only_profit"] = value.lower() == "on"
            await message.answer(
                f"✅ Profit-фильтр: <b>{settings['only_profit']}</b>",
                parse_mode="HTML"
            )
        except ValueError:
            await message.answer("❌ Используй: /profit on | off")

    # /price min max
    elif text.startswith("/price"):
        try:
            _, min_p, max_p = text.split()
            settings["min_price"] = float(min_p)
            settings["max_price"] = float(max_p)
            await message.answer(
                f"✅ Диапазон цен: <b>{min_p} – {max_p}</b>",
                parse_mode="HTML"
            )
        except ValueError:
            await message.answer("❌ Используй: /price MIN MAX")

@dp.callback_query()
async def stop_start_handler(call: CallbackQuery):
    if call.data == "stop_bot":
        settings["enabled"] = False
        await call.answer("⛔ Уведомления остановлены", show_alert=True)



# ---------- MAIN ----------

async def main():
    # запускаем watcher параллельно
    asyncio.create_task(watch(send_item, CHECK_INTERVAL))

    # запускаем приём команд
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())