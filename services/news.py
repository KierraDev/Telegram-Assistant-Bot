import feedparser
import time
from config import NEWS_RSS_URL

def get_latest_news(limit: int = 5) -> str:
    try:
        feed = feedparser.parse(NEWS_RSS_URL)
        if feed.bozo and not feed.entries:
            raise ValueError("RSS feed parsing error")
            
        entries = feed.entries[:limit]
        if not entries:
            return "📰 *Новости*\n\nНа данный момент свежих новостей не найдено."
            
        msg = f"📰 *Последние новости*\n"
        msg += f"⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯\n"
        
        for idx, entry in enumerate(entries, 1):
            title = entry.get("title", "Без названия")
            link = entry.get("link", "#")
            published = entry.get("published_parsed")
            
            time_str = ""
            if published:
                try:
                    time_str = f" 🕒 {time.strftime('%H:%M', published)}"
                except Exception:
                    pass
            
            clean_title = title.replace("[", "").replace("]", "").replace("(", "").replace(")", "")
            msg += f"{idx}. [{clean_title}]({link}){time_str}\n\n"
            
        msg += f"⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯\n"
        msg += f"🔗 _Источник: Lenta.ru_"
        return msg
    except Exception:
        return "❌ Не удалось загрузить ленту новостей."
