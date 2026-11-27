"""Анализ списка задач: проверка, подсчёт, лидеры, выборка (вариант 1)."""

def _is_int(value):
    # bool является подклассом int, поэтому isinstance не подходит
    return type(value) is int


def validate_todos(data):
    """Проверяет структуру списка задач. При нарушении бросает ValueError."""
    if not isinstance(data, list):
        raise ValueError("Корень JSON должен быть списком")

    seen_ids = set()
    for index, item in enumerate(data):
        where = f"запись №{index}"
        if not isinstance(item, dict):
            raise ValueError(f"{where}: ожидается объект (словарь)")

        for key in ("id", "userId", "title", "completed"):
            if key not in item:
                raise ValueError(f"{where}: отсутствует ключ '{key}'")

        for key in ("id", "userId"):
            value = item[key]
            if not _is_int(value) or value <= 0:
                raise ValueError(
                    f"{where}: '{key}' должен быть положительным целым числом"
                )

        title = item["title"]
        if not isinstance(title, str) or not title.strip():
            raise ValueError(f"{where}: 'title' должен быть непустой строкой")

        if type(item["completed"]) is not bool:
            raise ValueError(f"{where}: 'completed' должен быть логическим")

        if item["id"] in seen_ids:
            raise ValueError(f"{where}: повторяющийся id {item['id']}")
        seen_ids.add(item["id"])

    return True


def completion_counts(todos):
    """Количество выполненных задач для всех пользователей набора."""
    counts = {}
    for item in todos:
        user = item["userId"]
        counts.setdefault(user, 0)
        if item["completed"]:
            counts[user] += 1
    return counts


def top_users(counts):
    """Идентификаторы пользователей с максимумом выполненных задач."""
    if not counts:
        return []
    maximum = max(counts.values())
    if maximum == 0:
        return []
    return sorted(user for user, count in counts.items() if count == maximum)


def leader_task_ids(todos, leaders):
    """Идентификаторы завершённых задач лидеров в исходном порядке."""
    leader_set = set(leaders)
    return [
        item["id"]
        for item in todos
        if item["completed"] and item["userId"] in leader_set
    ]


def select_tasks(todos, user_id, parameter=None):
    """Вариант 1: все задачи указанного пользователя.

    Параметр не нужен (None). Порядок сохраняется, исходные записи
    не изменяются (возвращаются копии). Для неизвестного пользователя — [].
    """
    return [dict(item) for item in todos if item["userId"] == user_id]
