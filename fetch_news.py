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
        
    # Ищем ВСЕ ссылки, ведущие на /news/
    link_pattern = re.compile(r'<a\s+[^>]*href=["\']([^"\']*?/news/[^"\']+)["\'][^>]*>', re.IGNORECASE)
    matches = list(link_pattern.finditer(html))
    
    parsed_news = []
    seen_links = set()
    
    for match in matches:
        link = match.group(1)
        if link.startswith('/'):
            link = "https://xn----itbhkrq3b.xn--p1ai" + link
        
        if link in seen_links:
            continue
        seen_links.add(link)
        
        # Берем кусок HTML ПОСЛЕ ссылки (до 800 символов). Там обычно лежит заголовок и картинка.
        end_pos = min(len(html), match.end() + 800)
        context_block = html[match.end():end_pos]
        
        # Очищаем текст от HTML-тегов в этом блоке
        text_content = re.sub('<[^>]+>', ' ', context_block)
        text_content = re.sub(r'\s+', ' ', text_content).strip()
        
        # Ищем дату в этом тексте
        date_match = re.search(r'(\d{1,2}\s+[а-яА-Я]+\s+\d{4})', text_content)
        date_str = "Недавно"
        date_obj = datetime(1970, 1, 1)
        
        if date_match:
            date_str = date_match.group(1)
            parts = date_str.split()
            if len(parts) == 3:
                day = int(parts[0])
                month_name = parts[1].lower()
                year = int(parts[2])
                if month_name in months:
                    date_obj = datetime(year, months[month_name], day)

        # Формируем заголовок: берем текст, убираем дату и обрезаем до первого предложения
        title_part = text_content.split(date_str)[0].strip() if date_match else text_content
        
        # Обрезаем до первой точки, чтобы убрать анонс
        sentence_end = re.search(r'[.!?]', title_part)
        if sentence_end:
            title_part = title_part[:sentence_end.end()].strip()
            
        if len(title_part) > 80:
            title_part = title_part[:77] + "..."
            
        # Если заголовок получился пустым или слишком коротким, пропускаем
        if len(title_part) < 10:
            continue
            
        # Ищем картинку в этом же блоке
        image_url = None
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

        parsed_news.append({
            "title": title_part,
            "link": link,
            "date": date_str,
            "image": image_url,
            "date_obj": date_obj
        })
        
        if len(parsed_news) >= 10:
            break

    if parsed_news:
        # Сортируем по дате (от новых к старым)
        parsed_news.sort(key=lambda x: x['date_obj'], reverse=True)
        
        top_news = parsed_news[:4]
        
        for news in top_news:
            del news['date_obj']

        news_data = {"success": True, "news": top_news}
        
        with open('news.json', 'w', encoding='utf-8') as f:
            json.dump(news_data, f, ensure_ascii=False, indent=2)
            
        print(f"Успех! Сохранено {len(top_news)} новостей.")
        for n in top_news:
            print(f" - {n['title']} | {n['date']}")
    else:
        raise ValueError("Не удалось найти новости")

except Exception as e:
    print(f"Ошибка при скачивании: {e}")
    exit(1)
