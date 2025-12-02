from ipaddress import summarize_address_range

import aiogram
from aiogram import filters
import asyncio
from aiogram import F
from aiogram import types
from aiogram.types import InlineKeyboardMarkup, ReplyKeyboardMarkup

token = ""

bot = aiogram.Bot(token=token)
dp = aiogram.Dispatcher()

summ = 0
count_person = 1


@dp.message(filters.Command("start"))
async def start(message: types.Message, command: filters.CommandObject):
    await message.reply("Бот разделит счёт между участниками "
                        "и покажет сумму на одного, "
                        "без хранения данных о сессиях.\n\n"
                        "список доступных команд:\n"
                        "/controls - нажмите, чтобы выбрать команду\n"
                        "/split - нажмите, чтобы посчитать\n"
                        "/format - инструкции к команде 'split'\n"
                        "/tips - нажмите, чтобы рассчитать с чаевыми\n")


@dp.message(filters.Command("controls"))
async def controls(message:types.Message):

    keyboard = [
        [types.InlineKeyboardButton(text="Посчитать", callback_data="how_calc")],
        [types.InlineKeyboardButton(text="Отмена", callback_data="back")]
    ]

    await message.reply(
        "Что хотите сделать?",
        reply_markup=types.InlineKeyboardMarkup(
            inline_keyboard=keyboard)
    )


@dp.callback_query(F.data == "how_calc")
async def handler_callback(callback):

    await callback.message.edit_reply_markup(reply_markup=None)

    await callback.message.answer(
        "Для расчёта введите: /split <сумма> <человек> [<tip>]"
    )


@dp.callback_query(F.data == "back")
async def handler_back(callback):

    await callback.message.edit_reply_markup(reply_markup=None)

    await callback.message.answer(
        "ой! вы вернулись в начало\n"
        "список доступных команд:\n"
        "/controls - нажмите, чтобы выбрать команду\n"
        "/split - нажмите, чтобы посчитать\n"
        "/format - инструкции к команде 'split'\n"
        "/tips - нажмите, чтобы рассчитать с чаевыми\n"
    )


@dp.message(filters.Command("split"))
async def split(message: types.Message, command: filters.CommandObject):

    global summ, count_person

    if command.args:
        args = str(command.args).split()
    else:
        await message.reply("неправильный ввод, сори\n"
                            "введите 2 или 3 целочисленных аргумента через пробел")
        return

    summ = int(args[0])
    count_person = int(args[1])
    if len(args) == 2:
        res = (summ // count_person)
        surplus = summ % count_person
    elif len(args) == 3:
        tips = int(args[2])
        res = (summ//count_person) + ((summ*(tips/100))//count_person)
        surplus = (summ % count_person) + ((summ*(tips/100)) % count_person)
    else:
        await message.reply("неправильный ввод, сори\n"
                            "введите 2 или 3 целочисленных аргумента через пробел")
        return

    await message.reply(f"на каждого: {res}\n"
                        f"остаток: {surplus}")


@dp.message(filters.Command("format"))
async def format(message: types.Message, command: filters.CommandObject):
    await message.reply("Формат:\n"
                        "/split <сумма> <человек> [<tip>],\n"
                        "пример:\n"
                        "/split 1200 3\n"
                        "или\n"
                        "/split 1200 3 10 (10%)")


@dp.message(filters.Command("tips"))
async def tips(message: types.Message):

    keyboard = [
        [types.KeyboardButton(text=f"10%")],
        [types.KeyboardButton(text=f"20%")],
        [types.KeyboardButton(text=f"0%")],
    ]

    await message.reply(text=f"Хотите оставить чаевые?",
                        reply_markup=ReplyKeyboardMarkup(
                            keyboard=keyboard,
                            resize_keyboard=True)
                        )


@dp.message(F.text.endswith("%"))
async def for_tips(message: types.Message):
    tip = int(message.text[:-1:])
    global summ, count_person
    res = (summ // count_person) + ((summ * (tip / 100)) // count_person)
    surplus = (summ % count_person) + ((summ * (tip / 100)) % count_person)
    await message.reply(text=f"Учитывая {tip}% чаевых ({summ}),\n"
                             f" на каждого: {res};\n"
                             f" остаток: {surplus}",
                        reply_markup = types.ReplyKeyboardRemove())


# других хендлеров не будет
@dp.message(lambda message: True)
async def handler(message: types.Message):
    await message.reply("воспользуйтесь пожалуйста существующей командой")

async def main():
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())