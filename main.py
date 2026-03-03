import asyncio
import logging
import sys

from aiogram import Bot, Dispatcher, F
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from models.users import User
from aiogram.types import (
    Message,
    KeyboardButton,
    ReplyKeyboardMarkup,
    ReplyKeyboardRemove,
)

from config import settings


dp = Dispatcher()


users_db = {}



class Form(StatesGroup):
    name = State()
    birth_date = State()
    phone_number = State()



phone_btn = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="Telefonni ulashish", request_contact=True)]
    ],
    resize_keyboard=True,
    one_time_keyboard=True
)



@dp.message(CommandStart())
async def start_handler(message: Message, state: FSMContext):
    telegram_id = message.from_user.id

    if telegram_id in users_db:
        await message.answer("Siz allaqachon ro'yxatdan o'tgansiz ✅")
        return

    await state.set_state(Form.name)
    await message.answer("Xush kelibsiz \nIsmingizni kiriting:")



@dp.message(Form.name)
async def get_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await state.set_state(Form.birth_date)
    await message.answer("Tug'ilgan yilingizni kiriting:")


@dp.message(Form.birth_date)
async def get_birth_date(message: Message, state: FSMContext):
    await state.update_data(birth_date=message.text)
    await state.set_state(Form.phone_number)
    await message.answer(
        "Telefon raqamingizni yuboring:",
        reply_markup=phone_btn
    )


@dp.message(Form.phone_number)
async def get_phone(message: Message, state: FSMContext):

    if not message.contact:
        await message.answer(
            "Iltimos, telefonni tugma orqali yuboring 👇",
            reply_markup=phone_btn
        )
        return

    data = await state.get_data()
    telegram_id = message.from_user.id

    users_db[telegram_id] = {
        "name": data["name"],
        "birth_date": data["birth_date"],
        "phone_number": message.contact.phone_number
    }

    await state.clear()

    await message.answer(
        "Siz muvaffaqiyatli ro'yxatdan o'tdingiz ✅",
        reply_markup=ReplyKeyboardRemove()
    )


@dp.message(F.text.startswith("/search"))
async def search_handler(message: Message):

    text = message.text.replace("/search", "").strip().lower()

    if not text:
        await message.answer("Qidirish uchun ism yoki telefon kiriting")
        return

    results = []

    for user in users_db.values():
        if (
            text in user["name"].lower()
            or text in user["phone_number"]
        ):
            results.append(user)

    if not results:
        await message.answer("Hech narsa topilmadi ❌ ")
        return

    response = ""

    for user in results:
        response += (
            f"👤 {user['name']}\n"
            f"📅 {user['birth_date']}\n"
            f"📞 {user['phone_number']}\n\n"
        )

    await message.answer(response)


async def main() -> None:
    bot = Bot(
        settings.TELEGRAM_BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    await dp.start_polling(bot)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, stream=sys.stdout)
    asyncio.run(main())







