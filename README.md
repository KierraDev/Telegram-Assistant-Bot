# Telegram Assistant Bot: Weather, Currency & News

An asynchronous Telegram assistant bot. Provides weather forecasts, CBR exchange rates with daily dynamics, and top news headlines.

## Features

- **🌦️ Weather Forecasts:** Fetches current weather and a 3-day forecast for any city using the **Open-Meteo** API (features automatic geocoding).
- **💵 CBR Currency Rates:** Shows USD, EUR, CNY, and GBP rates against the Russian Ruble (RUB) with rise/fall dynamics (📈/📉). Includes a global ER-API fallback.
- **📰 Top News Headlines:** Parses and formats the top 5 articles from Lenta.ru RSS feed with publication timestamps and direct links.
- **📱 Clean Navigation Menu:** Structured Reply Keyboard with custom buttons for quick interactions.
- **🛡️ Secure Markdown:** Safeguards message sending from parsing crashes due to unescaped symbols.

## Tech Stack

- **Framework:** `aiogram` (v3)
- **Language:** Python 3.8+
- **APIs:** Open-Meteo, CBR XML Daily, Lenta.ru RSS

## Getting Started

### Installation

1. Navigate to the `bot` directory.
2. Create a virtual environment:
   ```bash
   python -m venv .venv
   ```
3. Activate the virtual environment:
   - **Windows:**
     ```powershell
     .\.venv\Scripts\activate
     ```
   - **Linux / macOS:**
     ```bash
     source .venv/bin/activate
     ```
4. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Configuration

1. Copy the `.env.example` template to `.env`:
   ```bash
   cp .env.example .env
   ```
2. Insert your Telegram bot token obtained from [@BotFather](https://t.me/BotFather):
   ```env
   TELEGRAM_BOT_TOKEN=YOUR_BOT_TOKEN_HERE
   ```

### Run the Bot

Start the bot polling execution:
```bash
python bot.py
```
Upon successful start, you will see `Bot started...` printed in the terminal.
