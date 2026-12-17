import requests
import pandas as pd
import json
import os
from datetime import datetime


def fetch_and_backup(url: str, folder: str = "data"):
    """Делает GET-запрос и сохраняет ответ с датой в имени файла."""
    try:
        response = requests.get(url)
    except requests.exceptions.RequestException as e:
        print(f"Ошибка сети: {e}")
        return None

    if response.status_code != 200:
        print(f"Запрос не удался, статус-код: {response.status_code}")
        return None

    data = response.json()

    stamp = datetime.now().strftime("%Y-%m-%d")
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, f"users_{stamp}.json")

    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"Бэкап сохранён: {path}")
    return pd.DataFrame(data)


def main():
    url = "https://jsonplaceholder.typicode.com/users"
    df = fetch_and_backup(url)

    if df is None or df.empty:
        print("Данные не получены.")
        return

    print("\nЗадание 1. Статус-код запроса уже проверен внутри функции.")
    print(f"Всего пользователей получено: {len(df)}")

    # Задание 2. Разбор ответа: имена и email
    print("\nЗадание 2. Имена и email пользователей:")
    for user in df.itertuples(index=False):
        print(f"{user.name} - {user.email}")

    # Вложенное поле адрес
    print(f"\nГород первого пользователя: {df.iloc[0]['address']['city']}")

    # Задание 3. Данные API в DataFrame (плоские колонки)
    flat_cols = ["id", "name", "username", "email", "phone", "website"]
    df_flat = df[flat_cols]
    print("\nЗадание 3. Таблица из первых 5 строк:")
    print(df_flat.head())

    # Задание 4. Сохранение в CSV и JSON
    os.makedirs("data", exist_ok=True)
    df_flat.to_csv("data/users.csv", index=False)
    with open("data/users.json", "w", encoding="utf-8") as f:
        json.dump(df.to_dict(orient='records'), f, ensure_ascii=False, indent=2)
    print(f"\nЗадание 4. Файлы сохранены в папку data/: {os.listdir('data')}")

    # Задание 5. Грязные данные: пропуски и дубликаты
    dirty = [dict(u) for u in df.to_dict(orient='records')]
    dirty[0]["email"] = None  # пропуск
    dirty.append(dirty[1])    # дубликат
    df_dirty = pd.DataFrame(dirty)[["id", "name", "email"]]

    print("\nЗадание 5. Проверка грязных данных:")
    print("Пропуски по колонкам:")
    print(df_dirty.isnull().sum())
    print(f"Найдено дубликатов: {df_dirty.duplicated().sum()}")


if __name__ == "__main__":
    main()