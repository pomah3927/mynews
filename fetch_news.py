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

    parsed_news = []
    seen_links = set()

    # === ПРОХОД 1: Ищем по датам (нижняя сетка) ===
    date_matches = list(re.finditer(r'class=["\']b-slide-card__info__date["\']>(.*?)</', html, re.DOTALL))
    
    for match in date_matches:
        date_str = match.group(1).strip()
        date_obj = datetime(1970, 1, 1)
        parts = date_str.split()
        if len(parts) == 3 and parts[1].lower() in months:
            date_obj = datetime(int(parts[2]), months[parts[1].lower()], int(parts[0]))
            
        start_pos = max(0, match.start() - 1500)
        end_pos = min(len(html), match.end() + 500)
        context_block = html[start_pos:end_pos]
        
        link_match = re.search(r'<a href=["\']([^"\']*?/news/[^"\']+)["\']', context_block)
        if not link_match: continue
        link = link_match.group(1)
        if link in seen_links: continue
        seen_links.add(link)
        
        img_match = re.search(r'<img[^>]+src=["\']([^"\']+)["\']', context_block)
        image_url = img_match.group(1) if img_match else None
        
        title_match = re.search(r'class=["\']b-slide-card__info__title["\']>\s*(.*?)\s*<span', context_block, re.DOTALL)
        title = title_match.group(1).strip() if title_match else ""
        
        if not title:
            title_match = re.search(r'class=["\']b-slide-card__info__text["\']>\s*(.*?)\s*</div>', context_block, re.DOTALL)
            if title_match:
                title = title_match.group(1).strip()
                
        title = re.sub('<[^>]+>', '', title).strip()
        title = re.sub(r'\s+', ' ', title)
        if not title: title = "Заголовок не найден"
            
        parsed_news.append({
            "title": title, "link": link, "date": date_str, "image": image_url, "date_obj": date_obj
        })

    # === ПРОХОД 2: Ищем в верхнем слайдере (b-slider--item) ===
    item_pattern = re.compile(r'<div class="b-slider--item">(.*?)</div>\s*</div>', re.DOTALL)
    items = item_pattern.findall(html)
    
    for item_html in items:
        link_match = re.search(r'<a href=["\']([^"\']+)["\']', item_html)
        if not link_match: continue
        link = link_match.group(1)
        if link in seen_links: continue # Если уже нашли в проходе 1, пропускаем
        seen_links.add(link)

        img_match = re.search(r'<img[^>]+src=["\']([^"\']+)["\']', item_html)
        image_url = img_match.group(1) if img_match else None

        # Ищем заголовок в верхнем слайдере
        title_match = re.search(r'<span class="b-slide-card__info__title">\s*(.*?)\s*<span class="b-slide-card__info__text">', item_html, re.DOTALL)
        title = title_match.group(1).strip() if title_match else "Заголовок не найден"
        title = re.sub('<[^>]+>', '', title).strip()
        title = re.sub(r'\s+', ' ', title)

        # Ищем дату в верхнем слайдере
        date_match = re.search(r'<span class="b-slide-card__info__date">\s*(.*?)\s*</span>', item_html, re.DOTALL)
        date_str = date_match.group(1).strip() if date_match else "Недавно"
        
        date_obj = datetime(1970, 1, 1)
        parts = date_str.split()
        if len(parts) == 3 and parts[1].lower() in months:
            date_obj = datetime(int(parts[2]), months[parts[1].lower()], int(parts[0]))

        parsed_news.append({
            "title": title, "link": link, "date": date_str, "image": image_url, "date_obj": date_obj
        })

    if parsed_news:
        # Сортируем ВСЕ найденные новости по дате (от новых к старым)
        parsed_news.sort(key=lambda x: x['date_obj'], reverse=True)
        
        # Берем 4 самые свежие
        top_news = parsed_news[:4]
        
        for news in top_news:
            del news['date_obj']

        news_data = {"success": True, "news": top_news}
        
        with open('news.json', 'w', encoding='utf-8') as f:
            json.dump(news_data, f, ensure_ascii=False, indent=2)
            
        print(f"Успех! Найдено и сохранено {len(top_news)} новостей.")
        for n in top_news:
            print(f" - {n['date']} | {n['title']}")
    else:
        raise ValueError("Не удалось найти новости на странице")

except Exception as e:
    print(f"Ошибка при скачивании: {e}")
    exit(1)
