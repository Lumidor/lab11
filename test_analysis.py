import copy
import json
import unittest

from analysis import (
    completion_counts,
    leader_task_ids,
    select_tasks,
    top_users,
    validate_todos,
)

TODOS = [
    {"id": 1, "userId": 5, "title": "Ввод", "completed": True},
    {"id": 2, "userId": 5, "title": "Циклы", "completed": False},
    {"id": 3, "userId": 10, "title": "Строки", "completed": True},
    {"id": 4, "userId": 10, "title": "Файлы", "completed": True},
    {"id": 5, "userId": 5, "title": "Списки", "completed": True},
]


def ids(tasks):
    return [t["id"] for t in tasks]


class StudyDatasetTests(unittest.TestCase):
    def test_counts_leaders_and_saved_selection(self):
        counts = completion_counts(TODOS)
        self.assertEqual(counts, {5: 2, 10: 2})
        leaders = top_users(counts)
        self.assertEqual(leaders, [5, 10])
        self.assertEqual(leader_task_ids(TODOS, leaders), [1, 3, 4, 5])

    def test_validate_ok(self):
        self.assertTrue(validate_todos(TODOS))


class LeadersEdgeCases(unittest.TestCase):
    def test_empty_list(self):
        counts = completion_counts([])
        self.assertEqual(counts, {})
        self.assertEqual(top_users(counts), [])
        self.assertEqual(leader_task_ids([], []), [])

    def test_only_uncompleted(self):
        todos = [
            {"id": 1, "userId": 1, "title": "a", "completed": False},
            {"id": 2, "userId": 2, "title": "b", "completed": False},
        ]
        counts = completion_counts(todos)
        self.assertEqual(counts, {1: 0, 2: 0})
        leaders = top_users(counts)
        self.assertEqual(leaders, [])
        self.assertEqual(leader_task_ids(todos, leaders), [])

    def test_single_leader(self):
        todos = [
            {"id": 1, "userId": 1, "title": "a", "completed": True},
            {"id": 2, "userId": 1, "title": "b", "completed": True},
            {"id": 3, "userId": 2, "title": "c", "completed": True},
        ]
        counts = completion_counts(todos)
        self.assertEqual(top_users(counts), [1])
        self.assertEqual(leader_task_ids(todos, [1]), [1, 2])

    def test_several_leaders_tie(self):
        self.assertEqual(top_users({3: 4, 1: 4, 2: 1}), [1, 3])


class SelectTasksVariant1(unittest.TestCase):
    def test_table_example(self):
        self.assertEqual(ids(select_tasks(TODOS, 5)), [1, 2, 5])

    def test_order_preserved(self):
        self.assertEqual(ids(select_tasks(TODOS, 10)), [3, 4])

    def test_unknown_user(self):
        self.assertEqual(select_tasks(TODOS, 999), [])

    def test_empty_input(self):
        self.assertEqual(select_tasks([], 5), [])

    def test_source_not_modified(self):
        original = copy.deepcopy(TODOS)
        result = select_tasks(TODOS, 5)
        result[0]["title"] = "изменено"
        self.assertEqual(TODOS, original)

    def test_parameter_ignored(self):
        self.assertEqual(ids(select_tasks(TODOS, 5, 123)), [1, 2, 5])


class ValidationErrors(unittest.TestCase):
    def assert_invalid(self, data):
        with self.assertRaises(ValueError):
            validate_todos(data)

    def test_object_instead_of_list(self):
        self.assert_invalid({"id": 1})

    def test_record_not_dict(self):
        self.assert_invalid([1, 2])

    def test_duplicate_id(self):
        data = copy.deepcopy(TODOS)
        data[1]["id"] = 1
        self.assert_invalid(data)

    def test_missing_user_id(self):
        data = copy.deepcopy(TODOS)
        del data[0]["userId"]
        self.assert_invalid(data)

    def test_completed_string(self):
        data = copy.deepcopy(TODOS)
        data[0]["completed"] = "false"
        self.assert_invalid(data)

    def test_id_bool(self):
        data = copy.deepcopy(TODOS)
        data[0]["id"] = True
        self.assert_invalid(data)

    def test_user_id_bool(self):
        data = copy.deepcopy(TODOS)
        data[0]["userId"] = True
        self.assert_invalid(data)

    def test_non_positive_id(self):
        data = copy.deepcopy(TODOS)
        data[0]["id"] = 0
        self.assert_invalid(data)

    def test_empty_title(self):
        data = copy.deepcopy(TODOS)
        data[0]["title"] = "   "
        self.assert_invalid(data)

    def test_extra_keys_allowed(self):
        data = copy.deepcopy(TODOS)
        data[0]["note"] = None
        self.assertTrue(validate_todos(data))


class RoundTrip(unittest.TestCase):
    def test_json_roundtrip(self):
        text = json.dumps(select_tasks(TODOS, 5), ensure_ascii=False, indent=2)
        self.assertEqual(json.loads(text), select_tasks(TODOS, 5))

    def test_json_roundtrip_leaders(self):
        leaders = top_users(completion_counts(TODOS))
        saved = leader_task_ids(TODOS, leaders)
        self.assertEqual(json.loads(json.dumps(saved)), saved)


if __name__ == "__main__":
    unittest.main()
