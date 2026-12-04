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

try:
    print("Запрашиваем HTML страницу...")
    with urllib.request.urlopen(req, timeout=20) as response:
        html = response.read().decode('utf-8', errors='ignore')

    # Ищем первую ссылку на новость
    link_pattern = re.compile(r'<a\s+[^>]*href=["\']([^"\']*?/news/[^"\']+)["\']', re.IGNORECASE)
    match = link_pattern.search(html)
    
    if match:
        # Берем 1000 символов ДО и 1000 ПОСЛЕ ссылки
        start_pos = max(0, match.start() - 1000)
        end_pos = min(len(html), match.end() + 1000)
        debug_block = html[start_pos:end_pos]
        
        # Сохраняем кусок в файл, чтобы мы могли его изучить
        with open('debug.html', 'w', encoding='utf-8') as f:
            f.write(debug_block)
            
        print("Кусок HTML успешно сохранен в debug.html. Проверьте его в репозитории!")
    else:
        print("Ссылки на новости не найдены.")

except Exception as e:
    print(f"Ошибка: {e}")
    exit(1)
