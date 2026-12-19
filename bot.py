import os
import asyncio
import base64
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from openai import AsyncOpenAI, APIStatusError

BOT_TOKEN = os.getenv("BOT_TOKEN")

client = AsyncOpenAI(
    api_key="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",
    base_url="https://api.groq.com/openai/v1"
)

# Актуальная vision-модель (замена выключенной llama-3.2-11b-vision)
MODEL = "meta-llama/llama-4-scout-17b-16e-instruct"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

@dp.message(Command("start"))
async def start(message: types.Message):
    await message.answer("Привет! Пиши текст или кидай фото с заданием — решу.")

@dp.message()
async def handle_message(message: types.Message):
    messages = []

    if message.photo:
        # Скачиваем фото и переводим в base64 (надёжно, без публичного URL)
        photo = message.photo[-1]  # самое большое разрешение
        file = await bot.get_file(photo.file_id)
        raw = await bot.download_file(file.file_path)
        b64 = base64.b64encode(raw.read()).decode()

        caption = message.caption or "Реши задание на фото подробно."
        messages.append({
            "role": "user",
            "content": [
                {"type": "text", "text": caption},
                {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}}
            ]
        })
    elif message.text:
        messages.append({"role": "user", "content": message.text})
    else:
        return

    await message.answer("Думаю...")
    try:
        response = await client.chat.completions.create(
            model=MODEL,
            messages=messages,
            max_tokens=1024
        )
        await message.answer(response.choices[0].message.content)
    except APIStatusError as e:
        if e.status_code == 429:
            await message.answer("Слишком часто, подожди ~минуту.")
        else:
            await message.answer(f"Ошибка API: {e}")
    except Exception as e:
        await message.answer(f"Ошибка: {e}")

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
