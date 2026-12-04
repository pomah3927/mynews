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

# Словарь для перевода названий месяцев в числа
months = {
    'января': 1, 'февраля': 2, 'марта': 3, 'апреля': 4,
    'мая': 5, 'июня': 6, 'июля': 7, 'августа': 8,
    'сентября': 9, 'октября': 10, 'ноября': 11, 'декабря': 12
}

try:
    print("Запрашиваем HTML страницу...")
    with urllib.request.urlopen(req, timeout=20) as response:
        html = response.read().decode('utf-8', errors='ignore')
        
    link_pattern = re.compile(r'<a\s+[^>]*href=["\']([^"\']*?/news/[^"\']+)["\'][^>]*>(.*?)</a>', re.IGNORECASE | re.DOTALL)
    matches = link_pattern.findall(html)
    
    parsed_news = []
    seen_links = set()
    
    for link, raw_title in matches:
        if link.startswith('/'):
            link = "https://xn----itbhkrq3b.xn--p1ai" + link
        
        if link in seen_links:
            continue
        seen_links.add(link)
        
        clean_title = re.sub('<[^>]+>', ' ', raw_title)
        clean_title = re.sub(r'\s+', ' ', clean_title).strip()
        
        if len(clean_title) < 15:
            continue
            
        # --- Поиск картинки ---
        link_pos = html.find(f'href="{link}"')
        if link_pos == -1:
            short_link = link.replace("https://xn----itbhkrq3b.xn--p1ai", "")
            link_pos = html.find(f'href="{short_link}"')
            
        image_url = None
        if link_pos != -1:
            start_pos = max(0, link_pos - 1500)
            end_pos = min(len(html), link_pos + 1000)
            context_block = html[start_pos:end_pos]
            
            img_match = re.search(r'<img[^>]+src=["\']([^"\']+\.(?:jpg|jpeg|png|webp))["\']', context_block, re.IGNORECASE)
            if img_match:
                img_src = img_match.group(1)
                if img_src.startswith('/'):
                    image_url = "https://xn----itbhkrq3b.xn--p1ai" + img_src
                elif img_src.startswith('http'):
                    image_url = img_src
                elif img_src.startswith('//'):
                    image_url = "https:" + img_src
                else:
                    image_url = "https://xn----itbhkrq3b.xn--p1ai/" + img_src

        # --- Обработка даты ---
        date_match = re.search(r'(\d{1,2}\s+[а-яА-Я]+\s+\d{4})', clean_title)
        
        date_str = "Недавно"
        date_obj = datetime(1970, 1, 1) # Базовая дата на случай, если не найдем
        
        if date_match:
            date_str = date_match.group(1)
            # Пытаемся превратить "1 декабря 2026" в объект даты для сортировки
            parts = date_str.split()
            if len(parts) == 3:
                day = int(parts[0])
                month_name = parts[1].lower()
                year = int(parts[2])
                if month_name in months:
                    date_obj = datetime(year, months[month_name], day)

        # Обрезка заголовка (оставляем только первое предложение)
        title_part = clean_title.split(date_str)[0].strip() if date_match else clean_title
        sentence_end = re.search(r'[.!?]', title_part)
        if sentence_end:
            title_part = title_part[:sentence_end.end()].strip()
        if len(title_part) > 80:
            title_part = title_part[:77] + "..."

        parsed_news.append({
            "title": title_part,
            "link": link,
            "date": date_str,
            "image": image_url,
            "date_obj": date_obj # Сохраняем дату для сортировки (потом удалим)
        })
        
        # Собираем больше новостей (например, 10), чтобы было из чего выбирать
        if len(parsed_news) >= 10:
            break

    if parsed_news:
        # СОРТИРОВКА: Сортируем список по полю date_obj (от новых к старым)
        parsed_news.sort(key=lambda x: x['date_obj'], reverse=True)
        
        # Берем только 4 самые свежие
        top_news = parsed_news[:4]
        
        # Удаляем служебное поле date_obj перед сохранением
        for news in top_news:
            del news['date_obj']

        news_data = {"success": True, "news": top_news}
        
        with open('news.json', 'w', encoding='utf-8') as f:
            json.dump(news_data, f, ensure_ascii=False, indent=2)
            
        print(f"Успех! Отсортировано и сохранено {len(top_news)} самых свежих новостей.")
    else:
        raise ValueError("Не удалось найти новости на странице")

except Exception as e:
    print(f"Ошибка при скачивании: {e}")
    exit(1)
