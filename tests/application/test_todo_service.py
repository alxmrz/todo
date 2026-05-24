import unittest

from src.application.todo_service import TodoService
from src.domain.constants import PRIORITY_MEDIUM
from tests.fakes.in_memory_repository import InMemoryTaskRepository


class TestTodoService(unittest.TestCase):
    def setUp(self) -> None:
        self._repo = InMemoryTaskRepository()
        self._service = TodoService(self._repo)

    def test_add_task_returns_task(self) -> None:
        task = self._service.add_task("Title", "Desc", "01.01.2024")
        self.assertEqual(task.title, "Title")
        self.assertEqual(task.description, "Desc")
        self.assertEqual(task.date, "01.01.2024")
        self.assertEqual(task.status, "backlog")
        self.assertEqual(task.priority, PRIORITY_MEDIUM)
        self.assertIsNotNone(task.task_id)

    def test_get_all_tasks_empty(self) -> None:
        self.assertEqual(self._service.get_all_tasks(), [])

    def test_get_all_tasks_after_add(self) -> None:
        self._service.add_task("A", "desc A", "01.01.2024")
        self._service.add_task("B", "desc B", "02.02.2024")
        tasks = self._service.get_all_tasks()
        self.assertEqual(len(tasks), 2)

    def test_added_task_appears_in_get_all(self) -> None:
        task = self._service.add_task("Test", "Description", "15.06.2024")
        tasks = self._service.get_all_tasks()
        self.assertIn(task, tasks)

    def test_update_task_changes_fields(self) -> None:
        task = self._service.add_task("Old", "Old desc", "01.01.2024", "backlog")
        updated = self._service.update_task(task.task_id, "New", "New desc", "02.02.2024", "Решена", "Высокий")
        self.assertEqual(updated.title, "New")
        self.assertEqual(updated.description, "New desc")
        self.assertEqual(updated.date, "02.02.2024")
        self.assertEqual(updated.status, "Решена")
        self.assertEqual(updated.priority, "Высокий")
        self.assertEqual(updated.task_id, task.task_id)

    def test_update_task_reflected_in_get_all(self) -> None:
        task = self._service.add_task("Old", "", "")
        self._service.update_task(task.task_id, "New", "", "")
        tasks = self._service.get_all_tasks()
        self.assertEqual(len(tasks), 1)
        self.assertEqual(tasks[0].title, "New")
