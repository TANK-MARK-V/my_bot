from aiogram import F, Router, Bot
# Работа с сообщениями
from aiogram.types import Message
from aiogram.filters import Command, CommandObject
# Работа кнопками
# from aiogram.utils.keyboard import InlineKeyboardBuilder
# from aiogram.types import CallbackQuery


from scripts.Logs import autorisation
from scripts.UsersBase import find_user, update_user
from config import LEVELS


ban_subrouter = Router()  # Обработчик команд для админов


@ban_subrouter.message(Command("ban"))
async def admin_ban(msg: Message, command: CommandObject, bot: Bot):  # Забанить кого-то
    user = await autorisation(info=msg, bot=bot, need=LEVELS["data"])  # Авторизация пользователя
    if not user:
        return None
    
    if not command.args:
        await msg.reply(f"Некорректно введена команда")
        await user.log("Command /ban: пользователь не передал аргументов")
        return None
    args = command.args.split(' ')
    wanted = find_user(args[0])

    if not wanted:
        await msg.reply(f"Такого пользователя не существует")
        await user.log("Command /ban: искомый пользователь не существует:", command.args)
        return None
    
    try:
        if len(args) == 1:
            update_user(id = wanted.id, changes={"access": 0})
        else:
            update_user(id = wanted.id, changes={"access": 0, "ban": " ".join(args[1:])})
    except Exception as e:
        await msg.reply("Что-то пошло не так")
        await user.log(text=("Command /ban: что-то пошло не так", msg.text, *repr(e).split("\n")), folder="errors")
        return None
    
    text = f"Пользователь @{wanted.username} был заблокирован"
    if args[1:]:
        text += " по причине:\n" + ' '.join(args[1:])
    await msg.reply(text)
    await user.log("Command /ban:", *text.split('\n'))