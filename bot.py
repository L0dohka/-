import os
import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from openai import AsyncOpenAI, APIStatusError

BOT_TOKEN = os.getenv("BOT_TOKEN")

# OVHcloud — без ключа и без регистрации, блокировка РФ не мешает
client = AsyncOpenAI(
    api_key="none",  # заглушка, ключ не требуется
    base_url="https://oai.endpoints.kepler.ai.cloud.ovh.net/v1"
)

MODEL = "Qwen3.8-27B"  # если будет тормозить/лимит — поменяй на "Qwen3.5-9B"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

@dp.message(Command("start"))
async def start(message: types.Message):
    await message.answer("Привет! Пиши вопрос — отвечу через Qwen (OVHcloud).")

@dp.message()
async def handle_message(message: types.Message):
    if not message.text:
        return
    await message.answer("Думаю...")
    try:
        response = await client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": message.text}],
            max_tokens=1024
        )
        await message.answer(response.choices[0].message.content)
    except APIStatusError as e:
        if e.status_code == 429:
            await message.answer("Слишком часто, подожди ~минуту и повтори.")
        else:
            await message.answer(f"Ошибка API: {e}")
    except Exception as e:
        await message.answer(f"Ошибка: {e}")

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
