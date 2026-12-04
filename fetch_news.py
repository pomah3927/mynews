import urllib.request
import json

# Используем ваш Cloudflare Worker для обхода блокировки
url = "https://tiny-wind-053c.pomah3927.workers.dev/?url=https://xn----itbhkrq3b.xn--p1ai/api/news"

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}

req = urllib.request.Request(url, headers=headers)

try:
    print("Запрашиваем новости через Cloudflare Worker...")
    with urllib.request.urlopen(req, timeout=30) as response:
        data = response.read().decode('utf-8')
        
    # Проверка, что пришел не пустой ответ
    if not data.strip():
        raise ValueError("Сервер вернул пустой ответ")

    json_data = json.loads(data)
    
    with open('news.json', 'w', encoding='utf-8') as f:
        json.dump(json_data, f, ensure_ascii=False, indent=2)
        
    print("Успех! Новости сохранены в news.json")
except Exception as e:
    print(f"Ошибка при скачивании: {e}")
    exit(1)
