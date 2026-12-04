import urllib.request
import json
import re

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

    # Просто сохраняем первые 100 000 символов страницы для анализа
    # (этого должно хватить, чтобы увидеть блок с новостями)
    with open('debug_page.html', 'w', encoding='utf-8') as f:
        f.write(html[:100000])
        
    print("Страница успешно сохранена в debug_page.html")
    
    # Заглушка, чтобы Actions не падал
    with open('news.json', 'w', encoding='utf-8') as f:
        json.dump({"success": False, "news": []}, f)

except Exception as e:
    print(f"Ошибка: {e}")
    exit(1)
