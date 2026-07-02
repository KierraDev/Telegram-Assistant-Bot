import requests
from config import CURRENCY_CODES

def get_currency_rates() -> str:
    url = "https://www.cbr-xml-daily.ru/daily_json.js"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        valutes = data.get("Valute", {})
        date_str = data.get("Date", "")
        
        try:
            from datetime import datetime
            dt = datetime.fromisoformat(date_str)
            formatted_date = dt.strftime("%d.%m.%Y %H:%M")
        except Exception:
            formatted_date = date_str[:10] if date_str else "сегодня"
            
        msg = f"💵 *Курсы валют ЦБ РФ*\n"
        msg += f"📅 _Данные на: {formatted_date}_\n"
        msg += f"⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯\n"
        
        for code in CURRENCY_CODES:
            if code in valutes:
                val = valutes[code]
                name = val.get("Name", "")
                nominal = val.get("Nominal", 1)
                value = val.get("Value", 0.0)
                previous = val.get("Previous", 0.0)
                
                diff = value - previous
                if diff > 0:
                    trend = f"📈 (+{diff:.2f} ₽)"
                elif diff < 0:
                    trend = f"📉 ({diff:.2f} ₽)"
                else:
                    trend = "   (без изменений)"
                
                nominal_str = f"{nominal} " if nominal > 1 else ""
                short_name = name.split(" в ")[0].split(" к ")[0]
                
                msg += f"▫️ *{code}* ({short_name}):\n"
                msg += f"   `{nominal_str}{code} = {value:.2f} ₽`  {trend}\n\n"
                
        msg += f"⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯\n"
        msg += f"💡 _Курс обновляется один раз в день по рабочим дням ЦБ РФ._"
        return msg
    except Exception:
        return get_fallback_rates()

def get_fallback_rates() -> str:
    url = "https://open.er-api.com/v6/latest/USD"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        rates = data.get("rates", {})
        usd_rub = rates.get("RUB", 0.0)
        usd_eur = rates.get("EUR", 0.0)
        usd_cny = rates.get("CNY", 0.0)
        
        if usd_rub == 0.0:
            raise ValueError("RUB rate not found")
            
        eur_rub = usd_rub / usd_eur if usd_eur else 0.0
        cny_rub = usd_rub / usd_cny if usd_cny else 0.0
        
        msg = f"💵 *Курсы валют (Резервный API)*\n"
        msg += f"⚠️ _Основной сервер ЦБ РФ временно недоступен_\n"
        msg += f"⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯\n"
        msg += f"▫️ *USD* (Доллар США):\n   `1 USD = {usd_rub:.2f} ₽`\n\n"
        msg += f"▫️ *EUR* (Евро):\n   `1 EUR = {eur_rub:.2f} ₽`\n\n"
        msg += f"▫️ *CNY* (Китайский юань):\n   `1 CNY = {cny_rub:.2f} ₽`\n\n"
        msg += f"⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯\n"
        msg += f"💡 _Курсы рассчитаны на основе кросс-курсов мировых бирж._"
        return msg
    except Exception:
        return "❌ Не удалось получить данные о курсах валют."
