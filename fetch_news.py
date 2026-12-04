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

    print(f"Успешно скачано {len(html)} символов.")
    
    # Сохраняем первые 150 000 символов в файл debug_page.html
    with open('debug_page.html', 'w', encoding='utf-8') as f:
        f.write(html[:150000])
    print("Файл debug_page.html успешно создан!")

except Exception as e:
    print(f"Ошибка при скачивании: {e}")
    # Если произошла ошибка, мы все равно создаем файл, чтобы увидеть, в чем дело
    with open('debug_page.html', 'w', encoding='utf-8') as f:
        f.write(f"ОШИБКА ПРИ СКАЧИВАНИИ:\n{e}")

# Создаем пустой news.json, чтобы Actions не ругался
with open('news.json', 'w', encoding='utf-8') as f:
    json.dump({"success": False, "news": []}, f)

print("Скрипт завершил работу.")
