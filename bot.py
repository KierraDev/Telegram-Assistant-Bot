import asyncio
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
import config
from services.weather import get_weather_by_city
from services.currency import get_currency_rates
from services.news import get_latest_news

if not config.TELEGRAM_BOT_TOKEN or "your_telegram_bot_token" in config.TELEGRAM_BOT_TOKEN.lower():
    print("Error: TELEGRAM_BOT_TOKEN is not set.")
    exit(1)

bot = Bot(token=config.TELEGRAM_BOT_TOKEN)
dp = Dispatcher()

class WeatherStates(StatesGroup):
    waiting_for_city = State()

def get_main_keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🌦️ Погода"), KeyboardButton(text="💵 Курс валют")],
            [KeyboardButton(text="📰 Новости")]
        ],
        resize_keyboard=True
    )

async def send_safe_markdown(message: Message, text: str, reply_markup=None):
    try:
        await message.answer(
            text, 
            parse_mode="Markdown", 
            reply_markup=reply_markup, 
            disable_web_page_preview=True
        )
    except Exception:
        clean_text = text.replace("*", "").replace("_", "").replace("`", "")
        await message.answer(clean_text, reply_markup=reply_markup)

@dp.message(Command("start", "help"))
async def send_welcome(message: Message):
    welcome_text = (
        "👋 *Привет! Я твой персональный ассистент.*\n\n"
        "Я помогу тебе быстро узнать:\n"
        "🌦️ *Погоду* в любом городе\n"
        "💵 *Курс валют* ЦБ РФ с динамикой\n"
        "📰 *Последние новости* Lenta.ru\n\n"
        "Используй меню ниже для навигации 👇"
    )
    await send_safe_markdown(message, welcome_text, reply_markup=get_main_keyboard())

@dp.message(F.text == "🌦️ Погода")
async def handle_weather_request(message: Message, state: FSMContext):
    prompt = (
        "🏙️ *Введите название города* (например: `Москва`, `Санкт-Петербург`, `Токио`):\n\n"
        "Вы также можете нажать кнопку в меню, чтобы отменить."
    )
    await message.answer(prompt, parse_mode="Markdown")
    await state.set_state(WeatherStates.waiting_for_city)

@dp.message(F.text == "💵 Курс валют")
async def handle_currency_request(message: Message):
    status_msg = await message.answer("🔄 Получаю курсы валют...")
    rates_info = get_currency_rates()
    await status_msg.delete()
    await send_safe_markdown(message, rates_info, reply_markup=get_main_keyboard())

@dp.message(F.text == "📰 Новости")
async def handle_news_request(message: Message):
    status_msg = await message.answer("🔄 Загружаю свежие новости...")
    news_info = get_latest_news()
    await status_msg.delete()
    await send_safe_markdown(message, news_info, reply_markup=get_main_keyboard())

@dp.message(WeatherStates.waiting_for_city)
async def process_weather_step(message: Message, state: FSMContext):
    city = message.text.strip()
    
    if city in ["🌦️ Погода", "💵 Курс валют", "📰 Новости"]:
        await state.clear()
        if city == "🌦️ Погода":
            await handle_weather_request(message, state)
        elif city == "💵 Курс валют":
            await handle_currency_request(message)
        elif city == "📰 Новости":
            await handle_news_request(message)
        return
        
    status_msg = await message.answer(f"🔍 Ищу погоду в городе '{city}'...")
    weather_info = get_weather_by_city(city)
    await status_msg.delete()
    await send_safe_markdown(message, weather_info, reply_markup=get_main_keyboard())
    await state.clear()

@dp.message()
async def default_reply(message: Message):
    reply = (
        "🤖 Я не понял эту команду.\n\n"
        "Пожалуйста, используйте кнопки меню ниже, чтобы получить погоду, курсы валют или свежие новости."
    )
    await message.answer(reply, reply_markup=get_main_keyboard())

async def main():
    print("Bot started...")
    await dp.start_polling(bot)

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
