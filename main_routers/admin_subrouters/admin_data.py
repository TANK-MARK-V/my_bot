from aiogram import F, Router, Bot
# Работа с сообщениями
from aiogram.types import Message
from aiogram.filters import Command
# Работа кнопками
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import CallbackQuery
# Работа с FSM
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup


from scripts.Logs import autorisation
from scripts.UsersBase import find_user, update_user
from scripts.Verbs import write_verbs
from scripts.Lolgen.Lolgen import deleting
from config import LEVELS


data_subrouter = Router()  # Обработчик команд для админов


class RequestAdmin(StatesGroup):  # Сбор информации для редактирования таблицы
    verbs = State()
    id = State()
    user = State()
    words = State()


@data_subrouter.message(Command("data"))
async def data(msg: Message, bot: Bot):  # Редактировать файлы
    user = await autorisation(info=msg, bot=bot, need=LEVELS["data"])  # Авторизация пользователя
    if not user:
        return None
    
    builder = InlineKeyboardBuilder()
    builder.button(text="Неправильные глаголы", callback_data="change_verbs")
    builder.button(text="Пользователи", callback_data="change_users")
    builder.button(text="Слова для lolgen", callback_data="change_words")
    builder.adjust(1, 1, 1)

    await msg.reply("Что нужно редактировать?", reply_markup=builder.as_markup())
    await user.log("Command /data: начало работы")


@data_subrouter.callback_query(F.data.startswith("change_"))
async def data_callback(callback: CallbackQuery, bot: Bot, state: FSMContext):  # Обработка кнопок /data
    user = await autorisation(info=callback, bot=bot, need=LEVELS["data"])  # Авторизация пользователя
    if not user:
        return None
    
    # Как реагировать на запрос пользователя
    to_do = {
        "change_verbs": ("Введите слова, которые нужно добавить", RequestAdmin.verbs),
        "change_users": ("Введите id или username пользователя", RequestAdmin.id),
        "change_words": ("Введите слово, которое хотите удалить", RequestAdmin.words)
    }

    await state.set_state(to_do[callback.data][1])
    await callback.message.answer(to_do[callback.data][0])
    await callback.answer()
    await user.log(f"Callback /data: выбран вариант {callback.data}")


@data_subrouter.message(RequestAdmin.verbs)
async def get_verbs(msg: Message, bot: Bot, state: FSMContext):  # Добавление неправильных глаголы
    user = await autorisation(info=msg, bot=bot, need=LEVELS["data"])  # Авторизация пользователя
    if not user:
        return None
    
    text = msg.text.split('_')
    try:
        base, past, part = [], [], []
        for verb in text:
            kinds = verb.split('-')
            base.append(kinds[0])
            past.append(kinds[1])
            part.append(kinds[2])
        write_verbs(new_words=(base, past, part))
    except Exception as e:
        await msg.reply("Что-то пошло не так")
        await user.log(text=("FSM /data.verbs: произошла ошибка:", *repr(e).split("\n"), "Запрос: " + msg.text), folder="errors")
        return None
    
    await state.clear()
    await msg.reply("Глаголы были успешно добавлены")
    await user.log("FSM /data.verbs: слова были успешно добавлены в таблицу", "Запрос: " + msg.text)


@data_subrouter.message(RequestAdmin.id)
async def get_id(msg: Message, bot: Bot, state: FSMContext):  # Получение id пользователя, информацию о котором мы хотим изменить
    user = await autorisation(info=msg, bot=bot, need=LEVELS["data"])  # Авторизация пользователя
    if not user:
        return None
    
    wanted = find_user(info=msg.text)
    if not wanted:
        await msg.reply("Некорректно введена информация о пользователе")
        await user.log("FSM /data.id: пользователь некорректно ввёл информацию о пользователе", "Запрос: " + msg.text)
        return None
    
    await state.update_data(id=wanted.id)
    await state.set_state(RequestAdmin.user)
    await msg.reply("Пользователь " + " ~~~ ".join(wanted.get_info()) +
                    " найден.\nВведите изменения: доступны колонки \"id\", \"username\", \"access\", \"ban\"")
    await user.log("FSM /data.id: искомый пользователь найден:", " ~~~ ".join(wanted.get_info()))


@data_subrouter.message(RequestAdmin.user)
async def get_user(msg: Message, bot: Bot, state: FSMContext):  # Получение информации для изменения информации о пользователе
    user = await autorisation(info=msg, bot=bot, need=LEVELS["data"])  # Авторизация пользователя
    if not user:
        return None
    
    changes = {}
    for column in msg.text.split('\n'):
        key, value = column.split(": ")
        if key in ("id", "username", "access", "ban"):
            changes[key] = value
    id = (await state.get_data())["id"]
    try:
        update_user(id=id, changes=changes)
    except Exception as e:
        await msg.reply("Что-то пошло не так")
        await user.log(text=("FSM /data.user: произошла ошибка:", *repr(e).split("\n"), "Запрос: " + msg.text), folder="errors")
        return None
    
    await state.clear()
    await msg.reply("Данные о пользователе были успешно обновлены")
    await user.log("FSM /data.user: информация о пользователе была изменена, запрос:", *msg.text.split('\n'))


@data_subrouter.message(RequestAdmin.words)
async def delete_word(msg: Message, bot: Bot, state: FSMContext):  # Удаление слов из БД lolgen
    user = await autorisation(info=msg, bot=bot, need=LEVELS["data"])  # Авторизация пользователя
    if not user:
        return None
    
    words = msg.text.lower().split(' ')
    for word in words:
        result = deleting(word)
        await msg.reply(result)
        await user.log(f"FSM /data.words:", result)
    await state.clear()