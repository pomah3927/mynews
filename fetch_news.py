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

    # Ищем все заголовки (h1, h2, h3, h4) на странице
    title_pattern = re.compile(r'<h[1-4][^>]*>(.*?)</h[1-4]>', re.IGNORECASE | re.DOTALL)
    titles = title_pattern.findall(html)
    
    parsed_news = []
    seen_links = set()
    
    for raw_title in titles:
        # Очищаем заголовок от HTML-тегов
        clean_title = re.sub('<[^>]+>', ' ', raw_title)
        clean_title = re.sub(r'\s+', ' ', clean_title).strip()
        
        # Нас интересуют заголовки длиннее 15 символов (отсекаем "Меню" и прочее)
        if len(clean_title) < 15:
            continue
            
        # Ищем, есть ли внутри этого заголовка ссылка (или ссылка сразу перед ним)
        # Обычно в WordPress заголовок обернут в <a href="...">Заголовок</a>
        # Давайте найдем позицию этого заголовка в HTML
        title_pos = html.find(raw_title)
        if title_pos == -1:
            continue
            
        # Берем кусок HTML вокруг заголовка (1500 символов до и 1500 после)
        start_pos = max(0, title_pos - 1500)
        end_pos = min(len(html), title_pos + 1500)
        context_block = html[start_pos:end_pos]
        
        # Ищем ссылку на новость в этом куске
        link_match = re.search(r'href=["\']([^"\']*?/news/[^"\']+)["\']', context_block)
        if not link_match:
            continue
            
        link = link_match.group(1)
        if link.startswith('/'):
            link = "https://xn----itbhkrq3b.xn--p1ai" + link
            
        if link in seen_links:
            continue
        seen_links.add(link)
        
        # Ищем картинку в этом же куске HTML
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

        # Ищем дату в тексте заголовка или рядом с ним
        date_match = re.search(r'(\d{1,2}\s+[а-яА-Я]+\s+\d{4})', clean_title + " " + context_block)
        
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

        # Обрезаем заголовок до первого предложения, чтобы убрать анонс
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
        
        # Собираем максимум 10 новостей, чтобы потом отсортировать
        if len(parsed_news) >= 10:
            break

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
    else:
        raise ValueError("Не удалось найти заголовки новостей")

except Exception as e:
    print(f"Ошибка при скачивании: {e}")
    exit(1)
