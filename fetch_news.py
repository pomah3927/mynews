import urllib.request
import json
import re
from datetime import datetime

url = "https://xn----itbhkrq3b.xn--p1ai/"

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
    'Accept-Language': 'ru-RU,ru;q=0.8,en-US;q=0.5,en;q=0.3',
}

req = urllib.request.Request(url, headers=headers)

months = {
    'января': 1, 'февраля': 2, 'марта': 3, 'апреля': 4,
    'мая': 5, 'июня': 6, 'июля': 7, 'августа': 8,
    'сентября': 9, 'октября': 10, 'ноября': 11, 'декабря': 12
}

try:
    print("Запрашиваем HTML страницу...")
    with urllib.request.urlopen(req, timeout=20) as response:
        html = response.read().decode('utf-8', errors='ignore')

    # Ищем все блоки новостей. На сайте они обернуты в <div class="b-slider--item"> или <div class="b-slide-card">
    # Мы найдем все блоки, где есть класс b-slider--item
    item_pattern = re.compile(r'<div class="b-slider--item">(.*?)</div>\s*</div>', re.DOTALL)
    items = item_pattern.findall(html)
    
    parsed_news = []
    seen_links = set()

    for item_html in items:
        # 1. Ищем ссылку
        link_match = re.search(r'<a href=["\']([^"\']+)["\']', item_html)
        if not link_match:
            continue
        link = link_match.group(1)
        
        if link in seen_links:
            continue
        seen_links.add(link)

        # 2. Ищем картинку
        image_url = None
        img_match = re.search(r'<img[^>]+src=["\']([^"\']+)["\']', item_html)
        if img_match:
            image_url = img_match.group(1)

        # 3. Ищем заголовок (внутри span с классом b-slide-card__info__title)
        title_match = re.search(r'<span class="b-slide-card__info__title">\s*(.*?)\s*<span class="b-slide-card__info__text">', item_html, re.DOTALL)
        title = "Заголовок не найден"
        if title_match:
            title = title_match.group(1).strip()
            # Убираем лишние HTML-теги из заголовка (на всякий случай)
            title = re.sub('<[^>]+>', '', title).strip()

        # 4. Ищем дату (внутри span с классом b-slide-card__info__date)
        date_match = re.search(r'<span class="b-slide-card__info__date">\s*(.*?)\s*</span>', item_html, re.DOTALL)
        date_str = "Недавно"
        date_obj = datetime(1970, 1, 1)
        
        if date_match:
            date_str = date_match.group(1).strip()
            parts = date_str.split()
            if len(parts) == 3:
                day = int(parts[0])
                month_name = parts[1].lower()
                year = int(parts[2])
                if month_name in months:
                    date_obj = datetime(year, months[month_name], day)

        parsed_news.append({
            "title": title,
            "link": link,
            "date": date_str,
            "image": image_url,
            "date_obj": date_obj
        })

    # Если по классу b-slider--item не нашли, пробуем искать по b-slide-card (для нижних новостей)
    if not parsed_news:
        print("Пробуем найти новости во втором блоке...")
        card_pattern = re.compile(r'<div class="b-slide-card">(.*?)</div>\s*</div>\s*</div>', re.DOTALL)
        cards = card_pattern.findall(html)
        for card_html in cards:
            link_match = re.search(r'<a href=["\']([^"\']+)["\']', card_html)
            if not link_match: continue
            link = link_match.group(1)
            if link in seen_links: continue
            seen_links.add(link)

            img_match = re.search(r'<img[^>]+src=["\']([^"\']+)["\']', card_html)
            image_url = img_match.group(1) if img_match else None

            title_match = re.search(r'<div class="b-slide-card__info__text">\s*(.*?)\s*</div>', card_html, re.DOTALL)
            title = title_match.group(1).strip() if title_match else "Заголовок не найден"
            title = re.sub('<[^>]+>', '', title).strip()

            date_match = re.search(r'<div class="b-slide-card__info__date">\s*(.*?)\s*</div>', card_html, re.DOTALL)
            date_str = date_match.group(1).strip() if date_match else "Недавно"
            
            # Парсим дату для сортировки
            date_obj = datetime(1970, 1, 1)
            parts = date_str.split()
            if len(parts) == 3 and parts[1].lower() in months:
                date_obj = datetime(int(parts[2]), months[parts[1].lower()], int(parts[0]))

            parsed_news.append({
                "title": title,
                "link": link,
                "date": date_str,
                "image": image_url,
                "date_obj": date_obj
            })

    if parsed_news:
        # Сортируем по дате (от новых к старым)
        parsed_news.sort(key=lambda x: x['date_obj'], reverse=True)
        
        # Берем 4 самые свежие
        top_news = parsed_news[:4]
        
        # Удаляем служебное поле
        for news in top_news:
            del news['date_obj']

        news_data = {"success": True, "news": top_news}
        
        with open('news.json', 'w', encoding='utf-8') as f:
            json.dump(news_data, f, ensure_ascii=False, indent=2)
            
        print(f"Успех! Сохранено {len(top_news)} новостей.")
        for n in top_news:
            print(f" - {n['title']} | {n['date']}")
    else:
        raise ValueError("Не удалось найти новости на странице")

except Exception as e:
    print(f"Ошибка при скачивании: {e}")
    exit(1)
