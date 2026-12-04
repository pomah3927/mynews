import urllib.request
import json

# Адрес, откуда берем новости
url = "https://xn----itbhkrq3b.xn--p1ai/api/news"

# Маскируемся под обычный браузер, чтобы сайт не заблокировал запрос
req = urllib.request.Request(
    url, 
    headers={
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }
)

try:
    print("Запрашиваем новости...")
    with urllib.request.urlopen(req, timeout=30) as response:
        data = response.read().decode('utf-8')
        
    # Проверяем, что это валидный JSON
    json_data = json.loads(data)
    
    # Сохраняем в файл news.json
    with open('news.json', 'w', encoding='utf-8') as f:
        json.dump(json_data, f, ensure_ascii=False, indent=2)
        
    print("Успех! Новости сохранены в news.json")
except Exception as e:
    print(f"Ошибка при скачивании: {e}")
    # Если произошла ошибка, скрипт завершится с кодом 1, 
    # и мы увидим красный крестик в GitHub Actions
    exit(1)
