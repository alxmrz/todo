import unittest

from src.domain.comment import Comment


class TestComment(unittest.TestCase):
    def test_create_comment_with_all_fields(self) -> None:
        c = Comment(
            comment_id="c1",
            task_id="t1",
            text="Test comment",
            created_at="2026-05-24T10:00:00",
        )
        self.assertEqual(c.comment_id, "c1")
        self.assertEqual(c.task_id, "t1")
        self.assertEqual(c.text, "Test comment")
        self.assertEqual(c.created_at, "2026-05-24T10:00:00")
        self.assertIsNone(c.edited_at)

    def test_comment_with_edited_at(self) -> None:
        c = Comment(
            comment_id="c1",
            task_id="t1",
            text="Edited comment",
            created_at="2026-05-24T10:00:00",
            edited_at="2026-05-24T12:00:00",
        )
        self.assertEqual(c.edited_at, "2026-05-24T12:00:00")

    def test_comment_dataclass_equality(self) -> None:
        c1 = Comment("c1", "t1", "text", "2026-05-24T10:00:00")
        c2 = Comment("c1", "t1", "text", "2026-05-24T10:00:00")
        self.assertEqual(c1, c2)

    def test_comment_dataclass_inequality(self) -> None:
        c1 = Comment("c1", "t1", "text", "2026-05-24T10:00:00")
        c2 = Comment("c2", "t1", "other", "2026-05-24T10:00:00")
        self.assertNotEqual(c1, c2)
