import asyncio
import logging
import os

import requests
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.methods import DeleteWebhook
from aiogram.types import Message
from aiogram.enums import ChatAction

load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")
AI_API_KEY = os.getenv("AI_API_KEY")

if not TOKEN:
    raise ValueError("Не найден BOT_TOKEN в переменных окружения")

if not AI_API_KEY:
    raise ValueError("Не найден AI_API_KEY в переменных окружения")

logging.basicConfig(level=logging.INFO)

bot = Bot(TOKEN)
dp = Dispatcher()


@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer("Привет! Я бот с подключенной нейросетью, отправь свой запрос")


def get_ai_response(user_text: str, ai_api_key: str) -> str:
    url = "https://api.intelligence.io.solutions/api/v1/chat/completions"

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {ai_api_key}",
    }

    payload = {
        "model": "deepseek-ai/DeepSeek-V3.2",
        "messages": [
            {"role": "system", "content": "You are a helpful assistant"},
            {"role": "user", "content": user_text}
        ],
    }

    response = requests.post(url, headers=headers, json=payload, timeout=60)
    response.raise_for_status()
    result = response.json()

    return result["choices"][0]["message"]["content"]


async def keep_typing(chat_id: int):
    try:
        while True:
            await bot.send_chat_action(chat_id=chat_id, action=ChatAction.TYPING)
            await asyncio.sleep(4)
    except asyncio.CancelledError:
        pass


@dp.message()
async def filter_messages(message: Message):
    typing_task = asyncio.create_task(keep_typing(message.chat.id))

    try:
        text = await asyncio.to_thread(get_ai_response, message.text, AI_API_KEY)
        await message.answer(text)

    except Exception:
        logging.exception("Ошибка при запросе к API")
        await message.answer("Произошла ошибка при обращении к сервису.")
    finally:
        typing_task.cancel()


async def main():
    await bot(DeleteWebhook(drop_pending_updates=True))
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())