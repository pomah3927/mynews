import urllib.request
import json
import re
from urllib.parse import urlparse

url = "https://xn----itbhkrq3b.xn--p1ai/"

# Маскируемся под обычный браузер
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
    'Accept-Language': 'ru-RU,ru;q=0.8,en-US;q=0.5,en;q=0.3',
}

req = urllib.request.Request(url, headers=headers)

try:
    print("Запрашиваем HTML страницу...")
    with urllib.request.urlopen(req, timeout=20) as response:
        html = response.read().decode('utf-8', errors='ignore')
        
    print(f"Успешно скачано {len(html)} символов HTML.")
    
    # Ищем все теги <a> (ссылки) на странице
    # Регулярка ищет: <a href="ссылка" ...>Текст ссылки</a>
    # Мы ищем ссылки, в которых есть слово 'news' или которые ведут на этот же сайт
    link_pattern = re.compile(r'<a\s+[^>]*href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', re.IGNORECASE | re.DOTALL)
    matches = link_pattern.findall(html)
    
    parsed_news = []
    seen_links = set()
    
    for link, title in matches:
        # Очищаем заголовок от лишних HTML-тегов (например, <span>)
        clean_title = re.sub('<[^>]+>', '', title).strip()
        
        # Нас интересуют только ссылки, где есть 'news' или '/api/'
        # И где заголовок достаточно длинный (чтобы отсеять пустые ссылки и кнопки)
        if ('news' in link.lower() or '/api/' in link.lower()) and len(clean_title) > 10:
            
            # Делаем ссылку абсолютной (если она относительная)
            if link.startswith('/'):
                link = "https://xn----itbhkrq3b.xn--p1ai" + link
            
            # Избегаем дубликатов
            if link not in seen_links:
                seen_links.add(link)
                
                # Ищем картинку рядом со ссылкой (если есть)
                # Это сложно сделать точно, поэтому просто ставим заглушку
                # Если на сайте есть картинки, они могут подтянуться автоматически
                
                parsed_news.append({
                    "title": clean_title,
                    "link": link,
                    "date": "Недавно", # Сайт может не отдавать дату в ссылке, ставим заглушку
                    "image": None
                })
        
        if len(parsed_news) >= 4:
            break
            
    if not parsed_news:
        # Если вообще ничего не нашли, пробуем вытащить хоть какие-то ссылки на новости
        print("Стандартный поиск не дал результатов. Пробуем вытащить любые ссылки...")
        # Ищем просто все ссылки, ведущие на новости
        simple_links = re.findall(r'href=["\'](https?://[^"\']*?/news/[^"\']+)["\']', html)
        for link in simple_links[:4]:
            parsed_news.append({
                "title": "Новость (заголовок не распознан)",
                "link": link,
                "date": "Недавно",
                "image": None
            })

    if parsed_news:
        news_data = {"success": True, "news": parsed_news}
        with open('news.json', 'w', encoding='utf-8') as f:
            json.dump(news_data, f, ensure_ascii=False, indent=2)
        print(f"Успех! Найдено и сохранено {len(parsed_news)} новостей.")
    else:
        raise ValueError("Не удалось найти новости на странице")

except Exception as e:
    print(f"Ошибка при скачивании: {e}")
    exit(1)
