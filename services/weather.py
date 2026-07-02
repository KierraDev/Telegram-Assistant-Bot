import requests
from datetime import datetime
from config import get_weather_desc

def search_city(city_name: str):
    url = "https://geocoding-api.open-meteo.com/v1/search"
    params = {
        "name": city_name,
        "count": 1,
        "language": "ru",
        "format": "json"
    }
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        if "results" in data and len(data["results"]) > 0:
            result = data["results"][0]
            return {
                "lat": result["latitude"],
                "lon": result["longitude"],
                "name": result.get("name", city_name),
                "country": result.get("country", ""),
                "admin": result.get("admin1", "")
            }
    except Exception:
        pass
    return None

def get_weather_forecast(lat: float, lon: float, city_info: dict):
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m",
        "daily": "weather_code,temperature_2m_max,temperature_2m_min",
        "wind_speed_unit": "ms",
        "timezone": "auto",
        "forecast_days": 4
    }
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        current = data.get("current", {})
        temp = current.get("temperature_2m")
        feels_like = current.get("apparent_temperature")
        humidity = current.get("relative_humidity_2m")
        wind_speed = current.get("wind_speed_10m")
        w_code = current.get("weather_code", 0)
        
        w_desc, w_emoji = get_weather_desc(w_code)
        
        location_parts = [city_info["name"]]
        if city_info.get("admin"):
            location_parts.append(city_info["admin"])
        if city_info.get("country"):
            location_parts.append(city_info["country"])
        location_str = ", ".join(location_parts)
        
        msg = f"🌦️ *Погода: {location_str}*\n"
        msg += f"⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯\n"
        
        def format_temp(val):
            if val is None:
                return "н/д"
            return f"+{val}" if val > 0 else f"{val}"
            
        msg += f"🌡️ *Температура:* {format_temp(temp)}°C (ощущается как {format_temp(feels_like)}°C)\n"
        msg += f"✨ *Состояние:* {w_desc} {w_emoji}\n"
        msg += f"💧 *Влажность:* {humidity}%\n"
        msg += f"💨 *Ветер:* {wind_speed} м/с\n"
        msg += f"⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯\n"
        msg += f"📅 *Прогноз на ближайшие дни:*\n\n"
        
        daily = data.get("daily", {})
        times = daily.get("time", [])
        daily_codes = daily.get("weather_code", [])
        temps_max = daily.get("temperature_2m_max", [])
        temps_min = daily.get("temperature_2m_min", [])
        
        days_added = 0
        for i in range(1, len(times)):
            if days_added >= 3:
                break
            try:
                date_obj = datetime.strptime(times[i], "%Y-%m-%d")
                date_str = date_obj.strftime("%d.%m")
                days_ru = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]
                day_name = days_ru[date_obj.weekday()]
                
                d_code = daily_codes[i]
                d_desc, d_emoji = get_weather_desc(d_code)
                t_max = format_temp(temps_max[i])
                t_min = format_temp(temps_min[i])
                
                msg += f"▫️ *{date_str} ({day_name}):* {t_min}°C ... {t_max}°C — {d_desc} {d_emoji}\n"
                days_added += 1
            except Exception:
                pass
                
        return msg
    except Exception:
        return "❌ Не удалось получить данные о погоде."
        
def get_weather_by_city(city_name: str) -> str:
    city_info = search_city(city_name)
    if not city_info:
        return f"🔍 *Город '{city_name}' не найден.*\n\nПожалуйста, проверьте правильность написания названия."
    return get_weather_forecast(city_info["lat"], city_info["lon"], city_info)
