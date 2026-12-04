import urllib.request
import json
import re

# Стучимся на главную страницу сайта, а не в API
url = "https://xn----itbhkrq3b.xn--p1ai/"

# Делаем вид, что мы реальный русский пользователь с Windows
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
    'Accept-Language': 'ru-RU,ru;q=0.8,en-US;q=0.5,en;q=0.3',
    'Connection': 'keep-alive',
    'Upgrade-Insecure-Requests': '1',
    'Sec-Fetch-Dest': 'document',
    'Sec-Fetch-Mode': 'navigate',
    'Sec-Fetch-Site': 'none',
    'Sec-Fetch-User': '?1',
    'Cache-Control': 'max-age=0'
}

req = urllib.request.Request(url, headers=headers)

try:
    print("Запрашиваем HTML страницу...")
    with urllib.request.urlopen(req, timeout=20) as response:
        html = response.read().decode('utf-8', errors='ignore')
        
    print(f"Успешно скачано {len(html)} символов HTML.")
    
    # Ищем JSON-LD (встроенные данные для поисковиков)
    # Сайты на WordPress (а этот сайт явно на нем) часто кладут новости туда
    matches = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.DOTALL)
    
    news_data = None
    for match in matches:
        try:
            data = json.loads(match)
            # Если нашли блок с новостями (обычно это ItemList или NewsArticle)
            if "@type" in data and data["@type"] in ["ItemList", "NewsArticle", "Blog"]:
                news_data = data
                break
            elif "@graph" in data:
                for item in data["@graph"]:
                    if item.get("@type") in ["ItemList", "NewsArticle", "Blog"]:
                        news_data = item
                        break
        except:
            continue

    # Если JSON-LD не нашли, пробуем вытащить через регулярные выражения (поиск ссылок на новости)
    if not news_data:
        print("JSON-LD не найден, пробуем парсить ссылки...")
        # Ищем все ссылки, которые ведут на /news/
        links = re.findall(r'href="(https://xn----itbhkrq3b\.xn--p1ai/news/[^"]+)"[^>]*>(.*?)</a>', html)
        
        # Собираем из них подобие JSON
        parsed_news = []
        for link, title in links[:4]:
            # Очищаем заголовок от HTML тегов
            clean_title = re.sub('<[^>]+>', '', title).strip()
            if clean_title:
                parsed_news.append({
                    "title": clean_title,
                    "link": link,
                    "date": "Сегодня",
                    "image": None
                })
        
        if parsed_news:
            news_data = {"success": True, "news": parsed_news}

    # Сохраняем результат
    if news_data:
        with open('news.json', 'w', encoding='utf-8') as f:
            json.dump(news_data, f, ensure_ascii=False, indent=2)
        print("Успех! Новости сохранены в news.json")
    else:
        raise ValueError("Не удалось найти новости на странице")

except Exception as e:
    print(f"Ошибка при скачивании: {e}")
    exit(1)
