import json
import socket
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

BASE_DIR = Path(__file__).resolve().parent
SAMPLE_FILE = BASE_DIR / "profile_sample.json"
OUTPUT_FILE = BASE_DIR / "profile.json"


def fetch_profile(login):
    if not login.strip():
        raise ValueError("Логин не должен быть пустым")
    url = "https://api.github.com/users/" + quote(login.strip(), safe="")
    request = Request(url, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "python-course-lab11",
    })
    with urlopen(request, timeout=10) as response:
        data = json.loads(response.read().decode("utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("login"), str):
        raise ValueError("Ответ не похож на профиль пользователя")
    return data


def load_sample(path=SAMPLE_FILE):
    with open(path, "r", encoding="utf-8") as file:
        data = json.load(file)
    if not isinstance(data, dict) or not isinstance(data.get("login"), str):
        raise ValueError("Файл не похож на профиль пользователя")
    return data


def print_profile(data, source):
    """Общая функция вывода профиля для обоих источников."""
    print(f"Источник: {source}")
    print(f"Логин: {data['login']}")
    # null (None) не заменяем выдуманными данными
    print(f"Имя: {data.get('name')}")


def choose_source():
    print("Выберите источник профиля:")
    print("1 — сеть (GitHub API)")
    print("2 — локальный пример (profile_sample.json)")
    while True:
        choice = input("Ваш выбор (1/2): ").strip()
        if choice in ("1", "2"):
            return choice
        print("Введите 1 или 2.")


def main():
    try:
        if choose_source() == "1":
            data = fetch_profile(input("Логин GitHub: "))
            with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
                json.dump(data, file, ensure_ascii=False, indent=2)
            print_profile(data, "GitHub API")
            print(f"Профиль сохранён: {data['login']}")
        else:
            data = load_sample()
            print_profile(data, "учебные локальные данные")
    except HTTPError as error:
        print(f"Сервер вернул HTTP {error.code}")
    except (URLError, TimeoutError, socket.timeout):
        print("Не удалось получить ответ по сети")
    except (ValueError, UnicodeDecodeError) as error:
        print(f"Ошибка данных: {error}")
    except FileNotFoundError:
        print("Файл не найден")
    except OSError as error:
        print(f"Ошибка доступа: {error}")


if __name__ == "__main__":
    main()
