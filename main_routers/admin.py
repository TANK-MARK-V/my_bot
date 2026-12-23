from aiogram import Router, Bot
# Работа с сообщениями
from aiogram.types import Message
from aiogram.filters import Command


from scripts.Logs import autorisation, can_read_logs
from scripts.UsersBase import get_user_list, find_user, update_user
from scripts.Verbs import write_verbs
from scripts.Lolgen.Lolgen import deleting
from config import LEVELS

from .admin_subrouters import *


admin_router = Router()  # Обработчик команд для админов


@admin_router.message(Command("admin"))
async def admin(msg: Message, bot: Bot):  # Получить уровень доступа
    user = await autorisation(info=msg, bot=bot)  # Авторизация пользователя
    if not user:
        return None

    await msg.reply(f"Вы обладаете правами доступа уровня {user.access}")
    await user.log(f"Command /admin: пользователь обладает правами доступа уровня {user.access}")


@admin_router.message(Command("users"))
async def user_list(msg: Message, bot: Bot):  # Получить список пользователей
    user = await autorisation(info=msg, bot=bot, need=LEVELS["users"])  # Авторизация пользователя
    if not user:
        return None
    
    text = []
    for line in sorted(get_user_list(), key=lambda user: user.access, reverse=True):
        text.append(f"{' ~~~ '.join(line.get_info())} ~~~ {line.access}" + (f" ~~~ {line.ban}" if line.ban else ''))
    await msg.reply('\n'.join(text))
    await user.log("Command /users: получена информация о пользователях")


admin_router.include_router(chat_subrouter)
admin_router.include_router(logs_subrouter)
admin_router.include_router(ban_subrouter)
admin_router.include_router(data_subrouter)