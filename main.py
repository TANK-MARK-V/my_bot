import asyncio
from aiogram import Bot, Dispatcher
from aiogram.enums.parse_mode import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.client.default import DefaultBotProperties

import config


# Основные роутеры
from main_routers import base_router, admin_router, free_router

# Роутеры для решения задач
from problem_routers import info_router, router_sti, router_evo, router_atom

# Развлекательные роутеры
from joy_routers import router_coding, router_verbs, router_lolgen, router_val


ROUTERS = [base_router, admin_router]  # Основные роутеры
ROUTERS += [info_router, router_lolgen, router_val, router_sti, router_coding]  # Развлекательные роутеры и решение задач
ROUTERS += [router_evo, router_atom, router_verbs]  # Роутеры, которые имеют FSM
ROUTERS += [free_router,]  # Обработчик пустых сообщений


async def main():
    print("Старт\n")
    bot = Bot(token=config.BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher(storage=MemoryStorage())
    dp.include_routers(*ROUTERS)
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())


if __name__ == "__main__":
    asyncio.run(main())