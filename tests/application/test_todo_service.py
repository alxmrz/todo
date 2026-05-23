import unittest

from src.application.todo_service import TodoService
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
