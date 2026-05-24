import unittest

from src.domain.constants import PRIORITY_MEDIUM, STATUS_BACKLOG
from src.domain.task import Task


class TestTask(unittest.TestCase):
    def test_create_task_with_all_fields(self) -> None:
        task = Task(task_id="1", title="Test", description="Desc", date="01.01.2024")
        self.assertEqual(task.task_id, "1")
        self.assertEqual(task.title, "Test")
        self.assertEqual(task.description, "Desc")
        self.assertEqual(task.date, "01.01.2024")
        self.assertEqual(task.status, STATUS_BACKLOG)
        self.assertEqual(task.priority, PRIORITY_MEDIUM)

    def test_task_dataclass_equality(self) -> None:
        t1 = Task(task_id="1", title="A", description="B", date="01.01.2024")
        t2 = Task(task_id="1", title="A", description="B", date="01.01.2024")
        self.assertEqual(t1, t2)

    def test_task_dataclass_inequality(self) -> None:
        t1 = Task(task_id="1", title="A", description="B", date="01.01.2024")
        t2 = Task(task_id="2", title="A", description="B", date="01.01.2024")
        self.assertNotEqual(t1, t2)

    def test_task_empty_date_allowed(self) -> None:
        task = Task(task_id="1", title="No date", description="", date="")
        self.assertEqual(task.date, "")

    def test_task_custom_status(self) -> None:
        task = Task(task_id="1", title="Test", description="", date="", status="В работе")
        self.assertEqual(task.status, "В работе")

    def test_task_custom_priority(self) -> None:
        task = Task(task_id="1", title="Test", description="", date="", priority="Высокий")
        self.assertEqual(task.priority, "Высокий")

    def test_task_default_priority(self) -> None:
        task = Task(task_id="1", title="Test", description="", date="")
        self.assertEqual(task.priority, PRIORITY_MEDIUM)
