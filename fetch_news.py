import urllib.request
import json
import re
from datetime import datetime
import xml.etree.ElementTree as ET

# Адрес RSS-ленты новостей
rss_url = "https://xn----itbhkrq3b.xn--p1ai/news/feed/"
# Если вдруг ссылка не сработает, попробуем стандартную
if not rss_url:
    rss_url = "https://xn----itbhkrq3b.xn--p1ai/feed/"

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
    'Accept-Language': 'ru-RU,ru;q=0.8,en-US;q=0.5,en;q=0.3',
}

months = {
    'января': 1, 'февраля': 2, 'марта': 3, 'апреля': 4,
    'мая': 5, 'июня': 6, 'июля': 7, 'августа': 8,
    'сентября': 9, 'октября': 10, 'ноября': 11, 'декабря': 12
}

parsed_news = []
seen_links = set()

try:
    print("Запрашиваем RSS-ленту...")
    req = urllib.request.Request(rss_url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as response:
        xml_data = response.read().decode('utf-8', errors='ignore')

    # Парсим XML
    root = ET.fromstring(xml_data)
    
    # Проходим по всем элементам item (это и есть новости)
    for item in root.findall('.//item'):
        title = item.find('title').text if item.find('title') is not None else "Заголовок не найден"
        link = item.find('link').text if item.find('link') is not None else ""
        pub_date = item.find('pubDate').text if item.find('pubDate') is not None else ""
        
        # Ищем картинку в описании (часто она лежит в теге enclosure или в description)
        image_url = None
        enclosure = item.find('enclosure')
        if enclosure is not None and 'url' in enclosure.attrib:
            image_url = enclosure.attrib['url']
        
        # Парсим дату из формата RSS (например, "Tue, 01 Dec 2026 10:00:00 +0300")
        date_obj = datetime(1970, 1, 1)
        date_str = "Недавно"
        
        if pub_date:
            try:
                # Пытаемся распарсить стандартную дату RSS
                # Формат: "Tue, 01 Dec 2026 10:00:00 +0300"
                dt = datetime.strptime(pub_date, "%a, %d %b %Y %H:%M:%S %z")
                date_obj = dt
                # Форматируем для вывода: "1 декабря 2026"
                day = dt.day
                month_num = dt.month
                # Ищем название месяца по номеру
                month_name = next((k for k, v in months.items() if v == month_num), "")
                date_str = f"{day} {month_name} {dt.year}"
            except ValueError:
                # Если формат другой, пробуем другие варианты
                try:
                    dt = datetime.strptime(pub_date, "%d %b %Y %H:%M:%S %z")
                    date_obj = dt
                    date_str = dt.strftime("%d %B %Y")
                except:
                    date_str = "Недавно"

        # Обрезаем заголовок до первого предложения
        clean_title = re.sub('<[^>]+>', '', title).strip()
        sentence_end = re.search(r'[.!?]', clean_title)
        if sentence_end:
            clean_title = clean_title[:sentence_end.end()].strip()
        if len(clean_title) > 80:
            clean_title = clean_title[:77] + "..."

        parsed_news.append({
            "title": clean_title,
            "link": link,
            "date": date_str,
            "image": image_url,
            "date_obj": date_obj
        })

    # Если RSS не сработал (или пустой), пробуем парсить HTML как запасной вариант
    if not parsed_news:
        print("RSS не сработал, пробуем HTML...")
        
        url = "https://xn----itbhkrq3b.xn--p1ai/"
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=20) as response:
            html = response.read().decode('utf-8', errors='ignore')

        # Ищем новости в HTML (упрощенный парсер)
        # Ищем блоки с датами и ссылками
        date_pattern = re.compile(r'(\d{1,2})\s+(января|февраля|марта|апреля|мая|июня|июля|августа|сентября|октября|ноября|декабря)\s+(\d{4})', re.IGNORECASE)
        
        # Проходим по всем датам в HTML
        for match in date_pattern.finditer(html):
            day = int(match.group(1))
            month_name = match.group(2).lower()
            year = int(match.group(3))
            
            if month_name not in months:
                continue
                
            date_obj = datetime(year, months[month_name], day)
            date_str = match.group(0)
            
            # Берем кусок HTML вокруг даты
            start_pos = max(0, match.start() - 2000)
            end_pos = min(len(html), match.end() + 2000)
            context_block = html[start_pos:end_pos]
            
            # Ищем ссылку и заголовок
            link_match = re.search(r'<a href=["\']([^"\']*?/news/[^"\']+)["\']', context_block)
            if not link_match:
                continue
                
            link = link_match.group(1)
            if link.startswith('/'):
                link = "https://xn----itbhkrq3b.xn--p1ai" + link
                
            if link in seen_links:
                continue
            seen_links.add(link)
            
            # Ищем картинку
            img_match = re.search(r'<img[^>]+src=["\']([^"\']+)["\']', context_block)
            image_url = img_match.group(1) if img_match else None
            
            # Ищем заголовок рядом с датой
            title_match = re.search(r'<span class="b-slide-card__info__title">\s*(.*?)\s*<span', context_block, re.DOTALL)
            title = title_match.group(1).strip() if title_match else "Заголовок не найден"
            title = re.sub('<[^>]+>', '', title).strip()
            
            parsed_news.append({
                "title": title,
                "link": link,
                "date": date_str,
                "image": image_url,
                "date_obj": date_obj
            })

    # Сохраняем результат
    if parsed_news:
        # Сортируем по дате (от новых к старым)
        parsed_news.sort(key=lambda x: x['date_obj'], reverse=True)
        
        # Берем 4 самые свежие
        top_news = parsed_news[:4]
        
        for news in top_news:
            del news['date_obj']

        news_data = {"success": True, "news": top_news}
        
        with open('news.json', 'w', encoding='utf-8') as f:
            json.dump(news_data, f, ensure_ascii=False, indent=2)
            
        print(f"Успех! Сохранено {len(top_news)} новостей.")
        for n in top_news:
            print(f" - {n['date']} | {n['title']}")
    else:
        raise ValueError("Не удалось найти новости ни в RSS, ни в HTML")

except Exception as e:
    print(f"Ошибка: {e}")
    exit(1)
