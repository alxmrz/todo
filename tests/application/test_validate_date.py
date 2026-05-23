import unittest

from src.application.todo_service import validate_date


class TestValidateDate(unittest.TestCase):
    def test_empty_string_returns_none(self) -> None:
        self.assertIsNone(validate_date(""))

    def test_valid_date_returns_none(self) -> None:
        self.assertIsNone(validate_date("15.06.2024"))

    def test_valid_date_another(self) -> None:
        self.assertIsNone(validate_date("01.01.2000"))

    def test_invalid_day_returns_error(self) -> None:
        result = validate_date("32.01.2024")
        self.assertIsNotNone(result)

    def test_invalid_month_returns_error(self) -> None:
        result = validate_date("15.13.2024")
        self.assertIsNotNone(result)

    def test_garbage_string_returns_error(self) -> None:
        result = validate_date("abc")
        self.assertIsNotNone(result)

    def test_not_a_leap_year_returns_error(self) -> None:
        result = validate_date("29.02.2023")
        self.assertIsNotNone(result)

    def test_leap_year_valid(self) -> None:
        self.assertIsNone(validate_date("29.02.2024"))
