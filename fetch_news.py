import urllib.request
import json
import re
from html import unescape

url = "https://xn----itbhkrq3b.xn--p1ai/"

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
        
    # Ищем все блоки, которые похожи на карточки новостей.
    # Мы ищем <a ...>ссылка</a> и смотрим, есть ли рядом <img ...>
    # Регулярка ищет блоки от <div или <article до </div> или </article>
    # Внутри блока ищем картинку (src) и ссылку (href)
    
    # Для надежности разобьем HTML на куски по тегам <a>
    # И для каждой ссылки на новость поищем картинку в 500 символах ПЕРЕД ней (обычно картинка идет до заголовка)
    
    link_pattern = re.compile(r'<a\s+[^>]*href=["\']([^"\']*?/news/[^"\']+)["\'][^>]*>(.*?)</a>', re.IGNORECASE | re.DOTALL)
    matches = link_pattern.findall(html)
    
    parsed_news = []
    seen_links = set()
    
    for link, raw_title in matches:
        # Делаем ссылку абсолютной
        if link.startswith('/'):
            link = "https://xn----itbhkrq3b.xn--p1ai" + link
        
        if link in seen_links:
            continue
        seen_links.add(link)
        
        # Очищаем заголовок
        clean_title = re.sub('<[^>]+>', ' ', raw_title)
        clean_title = re.sub(r'\s+', ' ', clean_title).strip()
        
        if len(clean_title) < 15:
            continue
            
        # --- ПОИСК КАРТИНКИ ---
        # Находим место в HTML, где находится эта ссылка
        link_pos = html.find(f'href="{link}"')
        if link_pos == -1:
            # Если ссылка относительная, ищем по-другому
            short_link = link.replace("https://xn----itbhkrq3b.xn--p1ai", "")
            link_pos = html.find(f'href="{short_link}"')
            
        image_url = None
        
        if link_pos != -1:
            # Берем кусок HTML вокруг ссылки (например, 1000 символов до и 500 после)
            start_pos = max(0, link_pos - 1500)
            end_pos = min(len(html), link_pos + 1000)
            context_block = html[start_pos:end_pos]
            
            # Ищем картинку в этом блоке
            img_match = re.search(r'<img[^>]+src=["\']([^"\']+\.(?:jpg|jpeg|png|webp))["\']', context_block, re.IGNORECASE)
            if img_match:
                img_src = img_match.group(1)
                # Если картинка относительная - делаем абсолютной
                if img_src.startswith('/'):
                    image_url = "https://xn----itbhkrq3b.xn--p1ai" + img_src
                elif img_src.startswith('http'):
                    image_url = img_src
                else:
                    # Иногда ссылки вида data:image или //site.com
                    if img_src.startswith('//'):
                        image_url = "https:" + img_src
                    else:
                        image_url = "https://xn----itbhkrq3b.xn--p1ai/" + img_src

        # Обработка даты и обрезка заголовка
        date_match = re.search(r'(\d{1,2}\s+[а-яА-Я]+\s+\d{4})', clean_title)
        date = date_match.group(1) if date_match else "Недавно"
        
        title_part = clean_title.split(date)[0].strip() if date_match else clean_title
        if len(title_part) > 80:
            sentence_end = re.search(r'[.!?]', title_part)
            if sentence_end:
                title_part = title_part[:sentence_end.end()].strip()
            else:
                title_part = title_part[:70] + "..."

        parsed_news.append({
            "title": title_part,
            "link": link,
            "date": date,
            "image": image_url # Теперь тут реальная ссылка с сайта!
        })
        
        if len(parsed_news) >= 4:
            break

    if parsed_news:
        news_data = {"success": True, "news": parsed_news}
        with open('news.json', 'w', encoding='utf-8') as f:
            json.dump(news_data, f, ensure_ascii=False, indent=2)
        print(f"Успех! Найдено {len(parsed_news)} новостей.")
        for n in parsed_news:
            print(f" - {n['title'][:30]}... | Картинка: {'ЕСТЬ' if n['image'] else 'НЕТ'}")
    else:
        raise ValueError("Не удалось найти новости на странице")

except Exception as e:
    print(f"Ошибка при скачивании: {e}")
    exit(1)
