import unittest

from src.application.todo_service import TodoService
from tests.fakes.in_memory_repository import InMemoryTaskRepository


class TestTodoServiceComments(unittest.TestCase):
    def setUp(self) -> None:
        self._repo = InMemoryTaskRepository()
        self._service = TodoService(self._repo)
        self._task = self._service.add_task("Title", "Desc", "01.01.2024")

    def test_add_comment_returns_comment(self) -> None:
        comment = self._service.add_comment(self._task.task_id, "Hello")
        self.assertEqual(comment.text, "Hello")
        self.assertEqual(comment.task_id, self._task.task_id)
        self.assertIsNotNone(comment.comment_id)
        self.assertIsNotNone(comment.created_at)
        self.assertIsNone(comment.edited_at)

    def test_get_comments_empty(self) -> None:
        self.assertEqual(self._service.get_comments(self._task.task_id), [])

    def test_get_comments_after_add(self) -> None:
        self._service.add_comment(self._task.task_id, "First")
        self._service.add_comment(self._task.task_id, "Second")
        comments = self._service.get_comments(self._task.task_id)
        self.assertEqual(len(comments), 2)

    def test_added_comment_appears_in_get_comments(self) -> None:
        comment = self._service.add_comment(self._task.task_id, "Test")
        comments = self._service.get_comments(self._task.task_id)
        self.assertIn(comment, comments)

    def test_update_comment_changes_text_and_sets_edited_at(self) -> None:
        comment = self._service.add_comment(self._task.task_id, "Original")
        updated = self._service.update_comment(comment.comment_id, "Updated")
        self.assertEqual(updated.text, "Updated")
        self.assertIsNotNone(updated.edited_at)

    def test_update_comment_reflected_in_get_comments(self) -> None:
        comment = self._service.add_comment(self._task.task_id, "Original")
        self._service.update_comment(comment.comment_id, "Updated")
        comments = self._service.get_comments(self._task.task_id)
        self.assertEqual(comments[0].text, "Updated")

    def test_delete_comment_removes_it(self) -> None:
        comment = self._service.add_comment(self._task.task_id, "To delete")
        self._service.delete_comment(comment.comment_id)
        comments = self._service.get_comments(self._task.task_id)
        self.assertEqual(comments, [])

    def test_task_cascade_delete_removes_comments(self) -> None:
        self._service.add_comment(self._task.task_id, "C1")
        self._service.add_comment(self._task.task_id, "C2")
        self._service.delete_task(self._task.task_id)
        self.assertEqual(self._service.get_comments(self._task.task_id), [])

    def test_comments_isolated_per_task(self) -> None:
        task2 = self._service.add_task("Task 2", "", "")
        self._service.add_comment(self._task.task_id, "For task 1")
        self._service.add_comment(task2.task_id, "For task 2")
        self.assertEqual(len(self._service.get_comments(self._task.task_id)), 1)
        self.assertEqual(len(self._service.get_comments(task2.task_id)), 1)
