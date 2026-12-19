import os
import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from openai import AsyncOpenAI, APIStatusError

BOT_TOKEN = os.getenv("BOT_TOKEN")

# Groq — бесплатно, без карты, Qwen есть
client = AsyncOpenAI(
    api_key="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",
    base_url="https://api.groq.com/openai/v1"
)

MODEL = "qwen/qwen3.8-27b"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

@dp.message(Command("start"))
async def start(message: types.Message):
    await message.answer("Привет! Пиши вопрос — отвечу через Qwen (Groq).")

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
