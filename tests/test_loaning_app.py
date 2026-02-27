import unittest

from loaning_app import LoaningApp


class LoaningAppTests(unittest.TestCase):
    def setUp(self) -> None:
        self.app = LoaningApp()
        self.app.add_item("bk001", "Clean Code")
        self.app.add_borrower("u001", "Alice")

    def test_loan_item_marks_item_as_loaned(self) -> None:
        loan = self.app.loan_item("bk001", "u001")

        self.assertEqual(loan.item_id, "bk001")
        self.assertEqual(loan.borrower_id, "u001")
        self.assertTrue(self.app.items["bk001"].is_loaned)
        self.assertEqual(len(self.app.open_loans()), 1)

    def test_return_item_closes_loan(self) -> None:
        self.app.loan_item("bk001", "u001")
        returned = self.app.return_item("bk001")

        self.assertFalse(self.app.items["bk001"].is_loaned)
        self.assertFalse(returned.is_open)
        self.assertEqual(len(self.app.open_loans()), 0)

    def test_cannot_loan_already_loaned_item(self) -> None:
        self.app.loan_item("bk001", "u001")

        with self.assertRaises(ValueError):
            self.app.loan_item("bk001", "u001")

    def test_unknown_entities_raise_errors(self) -> None:
        with self.assertRaises(ValueError):
            self.app.loan_item("does-not-exist", "u001")

        with self.assertRaises(ValueError):
            self.app.loan_item("bk001", "missing-user")


if __name__ == "__main__":
    unittest.main()
