from aiogram import Router, Bot
# Работа с сообщениями
from aiogram.types import Message
from aiogram.filters import Command, CommandObject
# Работа с FSM
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup


from scripts.Logs import autorisation
from scripts.UsersBase import find_user
from config import LEVELS


chat_subrouter = Router()  # Обработчик команд для админов


class AdminChatFSM(StatesGroup):
    chat = State()


@chat_subrouter.message(Command("chat"))
async def admin_chat(msg: Message, command: CommandObject, bot: Bot, state: FSMContext):  # Написать другому пользователю
    user = await autorisation(info=msg, bot=bot, need=LEVELS["chat"])  # Авторизация пользователя
    if not user:
        return None

    if "chat" in (await state.get_data()).keys():  # Если пользователь уже начал отправку сообщений
        await state.clear()
        await msg.reply("Сообщения больше не отправляются")
        await user.log("Command /chat: пользователь закончил чат") 
        return None
    if not command.args:  # Если пользователь не передал никакой информации
        await msg.reply(f"Нужно указать информацию о пользователе, например\n/chat {user.username}")
        await user.log("Command /chat: нет информации о пользователе")
        return None
    
    wanted = find_user(info=command.args)  # Пробуем найти пользователя по запросу
    if not wanted:
        await msg.reply("Такого пользователя не существует")
        await user.log("Command /chat: искомый пользователь не существует:", command.args)
        return None    
    
    await state.set_state(AdminChatFSM.chat)
    await state.update_data(chat=wanted)
    await msg.reply(f'Пользователь {" ~~~ ".join(wanted.get_info())} найден. Напишите сообщение')
    await user.log("Command /chat - пользователь начал чат с другим пользователем:", " ~~~ ".join(wanted.get_info()))


@chat_subrouter.message(AdminChatFSM.chat)
async def chat_fsm(msg: Message, bot: Bot, state: FSMContext):  # Чат с другим пользователем
    user = await autorisation(info=msg, bot=bot)  # Авторизация пользователя
    if not user:
        return None

    try:
        wanted = (await state.get_data())["chat"]
        await bot.send_message(wanted.id, msg.text)
        await msg.reply("Сообщение успешно отправлено")
        await user.log("FSM /chat: пользователь написал другому пользователю:", msg.text)
    except Exception:  # Возможно, символы "<" и ">" мешают отправке
        try:
            await bot.send_message(wanted.id, msg.text.replace('<', '').replace('>', ''))
            await msg.reply("Сообщение успешно отправлено без запрещённых знаков")
            await user.log("FSM /chat: пользователь написал другому пользователю без знаков \"<\" и \">\":", msg.text)
        except Exception as e:  # Отправка невозможна
            await msg.reply("Сообщение не отправилось")
            await user.log(text=("FSM /chat: пользователь не смог написать пользователю:", msg.text, *repr(e).split("\n")), folder="errors")

