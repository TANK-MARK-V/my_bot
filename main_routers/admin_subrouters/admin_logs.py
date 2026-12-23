from aiogram import Router, Bot
# Работа с сообщениями
from aiogram.types import Message, FSInputFile
from aiogram.filters import Command, CommandObject


from scripts.Logs import autorisation, can_read_logs
from scripts.UsersBase import find_user
from config import LEVELS


logs_subrouter = Router()  # Обработчик команд для админов


@logs_subrouter.message(Command("logs"))
async def admin_logs(msg: Message, command: CommandObject, bot: Bot):  # Получить логи
    user = await autorisation(info=msg, bot=bot, need=LEVELS["logs"])  # Авторизация пользователя
    if not user:
        return None
    
    args = command.args
    if not args:  # Если command.args изначально пусто, то делаем вид, будто там были "daily_logs"
        args = "daily_logs"
    
    args = args.split()
    if len(args) == 1:  # Такая длина означает только просмотр daily_logs без даты
        if "daily" not in args[0]:
            await msg.reply("Некорректные аргументы")
            await user.log("Command /logs: пользователь ввёл некорректные аргументы:", command.args)
            return None
        else:
            args[0] = "daily_logs"
            args.append(False)  # False означает, что этот элемент нужно будет заменить текущей датой
    
    elif len(args) == 2:  # Такая длина означает либо daily_logs с датой, либо логи пользователя без даты
        if args[0] in ("logs", "errors"):  # Сюда потом добавлять уровни логирования
            wanted = find_user(args[1])
            if not wanted:
                await msg.reply("Такого пользователя не существует")
                await user.log("Command /logs: искомого пользователя не существует:", command.args)
                return None
            args[1] = str(wanted.id)
            args.append(False)
        elif "daily" not in args[0]:
            await msg.reply("Некорректные аргументы")
            await user.log("Command /logs: пользователь ввёл некорректные аргументы:", command.args)
            return None
        else:
            args[0] = "daily_logs"
    
    elif len(args) == 3:  # Такая длина означает только логи пользователя с датой
        if args[0] not in ("logs", "errors"):  # Сюда потом добавлять уровни логирования
            await msg.reply("Некорректные аргументы")
            await user.log("Command /logs: пользователь ввёл некорректные аргументы:", command.args)
            return None
        wanted = find_user(args[1])
        if not wanted:
            await msg.reply("Такого пользователя не существует")
            await user.log("Command /logs: искомого пользователя не существует:", command.args)
            return None
        args[1] = str(wanted.id)
    
    file_path = can_read_logs(args)
    if not file_path:  # Такого файла не существует
        await msg.reply("Такого файла не существует")
        await user.log("Command /logs: такого файла не существует", f"{command.args} ~ {'/'.join(args)}")
    else:
        await msg.reply_document(FSInputFile(file_path), caption="Файл найден")
        await user.log(f"Command /logs: файл {file_path} найден")