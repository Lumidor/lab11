import json
from pathlib import Path

from analysis import (
    completion_counts,
    leader_task_ids,
    select_tasks,
    top_users,
    validate_todos,
)

BASE_DIR = Path(__file__).resolve().parent
TODOS_FILE = BASE_DIR / "todos.json"
LEADERS_FILE = BASE_DIR / "leaders.json"
SELECTED_FILE = BASE_DIR / "selected.json"


def read_user_id():
    """Запрашивает положительный целый user_id, повторяя ввод при ошибке."""
    while True:
        text = input("Введите user_id (положительное целое): ").strip()
        try:
            value = int(text)
        except ValueError:
            print("Ошибка: нужно целое число.")
            continue
        if value <= 0:
            print("Ошибка: число должно быть положительным.")
            continue
        return value


def load_todos(path):
    with open(path, "r", encoding="utf-8") as file:
        data = json.load(file)
    validate_todos(data)
    return data


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)


def main():
    try:
        todos = load_todos(TODOS_FILE)
        counts = completion_counts(todos)
        leaders = top_users(counts)
        leaders_tasks = leader_task_ids(todos, leaders)

        user_id = read_user_id()
        selected = select_tasks(todos, user_id)

        # Результаты сохраняются только после успешной проверки и анализа,
        # поэтому при ошибке входных данных прежние файлы не перезаписываются.
        save_json(LEADERS_FILE, leaders_tasks)
        save_json(SELECTED_FILE, selected)
    except FileNotFoundError:
        print(f"Файл не найден: {TODOS_FILE.name}")
        return
    except UnicodeDecodeError as error:
        print(f"Неправильная кодировка файла (нужна UTF-8): {error}")
        return
    except json.JSONDecodeError as error:
        # JSONDecodeError — подкласс ValueError, поэтому обработчик стоит раньше
        print(f"Некорректный JSON: {error}")
        return
    except ValueError as error:
        print(f"Ошибка структуры данных: {error}")
        return
    except OSError as error:
        print(f"Ошибка доступа к файлу: {error}")
        return

    print("Количество выполненных задач:", counts)
    print("Лидеры:", leaders)
    print("Завершённые задачи лидеров:", leaders_tasks)
    print(f"Задачи пользователя {user_id}: {[t['id'] for t in selected]}")
    print("Результаты сохранены: leaders.json, selected.json")


if __name__ == "__main__":
    main()
