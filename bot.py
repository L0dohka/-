import os
import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
import openai

BOT_TOKEN = os.getenv("BOT_TOKEN")
QWEN_API_KEY = os.getenv("QWEN_API_KEY")
QWEN_BASE_URL = os.getenv("QWEN_BASE_URL", "https://dashscope-intl.aliyuncs.com/compatible-mode/v1")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

client = openai.AsyncOpenAI(api_key=QWEN_API_KEY, base_url=QWEN_BASE_URL)

@dp.message(Command("start"))
async def start(message: types.Message):
    await message.answer("Привет! Напиши мне любой вопрос, я отвечу через Qwen.")

@dp.message()
async def handle_message(message: types.Message):
    if not message.text:
        return
    await message.answer("Думаю...")
    try:
        response = await client.chat.completions.create(
            model="qwen-plus",
            messages=[{"role": "user", "content": message.text}]
        )
        answer = response.choices[0].message.content
        await message.answer(answer)
    except Exception as e:
        await message.answer(f"Ошибка: {e}")

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
