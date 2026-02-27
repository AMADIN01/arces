from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional


@dataclass
class Item:
    item_id: str
    name: str
    is_loaned: bool = False


@dataclass
class Borrower:
    borrower_id: str
    name: str


@dataclass
class Loan:
    item_id: str
    borrower_id: str
    loaned_at: datetime = field(default_factory=datetime.utcnow)
    returned_at: Optional[datetime] = None

    @property
    def is_open(self) -> bool:
        return self.returned_at is None


class LoaningApp:
    def __init__(self) -> None:
        self.items: Dict[str, Item] = {}
        self.borrowers: Dict[str, Borrower] = {}
        self.loans: List[Loan] = []

    def add_item(self, item_id: str, name: str) -> Item:
        if item_id in self.items:
            raise ValueError(f"Item '{item_id}' already exists")
        item = Item(item_id=item_id, name=name)
        self.items[item_id] = item
        return item

    def add_borrower(self, borrower_id: str, name: str) -> Borrower:
        if borrower_id in self.borrowers:
            raise ValueError(f"Borrower '{borrower_id}' already exists")
        borrower = Borrower(borrower_id=borrower_id, name=name)
        self.borrowers[borrower_id] = borrower
        return borrower

    def loan_item(self, item_id: str, borrower_id: str) -> Loan:
        item = self.items.get(item_id)
        if not item:
            raise ValueError(f"Unknown item '{item_id}'")
        if borrower_id not in self.borrowers:
            raise ValueError(f"Unknown borrower '{borrower_id}'")
        if item.is_loaned:
            raise ValueError(f"Item '{item_id}' is already loaned")

        loan = Loan(item_id=item_id, borrower_id=borrower_id)
        item.is_loaned = True
        self.loans.append(loan)
        return loan

    def return_item(self, item_id: str) -> Loan:
        item = self.items.get(item_id)
        if not item:
            raise ValueError(f"Unknown item '{item_id}'")
        if not item.is_loaned:
            raise ValueError(f"Item '{item_id}' is not currently loaned")

        for loan in reversed(self.loans):
            if loan.item_id == item_id and loan.is_open:
                loan.returned_at = datetime.utcnow()
                item.is_loaned = False
                return loan

        raise RuntimeError(f"Loan record not found for item '{item_id}'")

    def open_loans(self) -> List[Loan]:
        return [loan for loan in self.loans if loan.is_open]

    def loan_history(self) -> List[Loan]:
        return list(self.loans)


def _print_help() -> None:
    print(
        "\nCommands:\n"
        "  help\n"
        "  add_item <item_id> <name>\n"
        "  add_borrower <borrower_id> <name>\n"
        "  loan <item_id> <borrower_id>\n"
        "  return <item_id>\n"
        "  list_items\n"
        "  list_open_loans\n"
        "  list_history\n"
        "  exit\n"
    )


def main() -> None:
    app = LoaningApp()
    print("Loaning App CLI")
    _print_help()

    while True:
        raw = input("> ").strip()
        if not raw:
            continue

        parts = raw.split()
        command = parts[0].lower()
        args = parts[1:]

        try:
            if command == "help":
                _print_help()
            elif command == "add_item" and len(args) >= 2:
                item_id = args[0]
                name = " ".join(args[1:])
                item = app.add_item(item_id, name)
                print(f"Added item: {item.item_id} - {item.name}")
            elif command == "add_borrower" and len(args) >= 2:
                borrower_id = args[0]
                name = " ".join(args[1:])
                borrower = app.add_borrower(borrower_id, name)
                print(f"Added borrower: {borrower.borrower_id} - {borrower.name}")
            elif command == "loan" and len(args) == 2:
                loan = app.loan_item(args[0], args[1])
                print(
                    f"Loan created: item={loan.item_id}, borrower={loan.borrower_id}, at={loan.loaned_at.isoformat()}"
                )
            elif command == "return" and len(args) == 1:
                loan = app.return_item(args[0])
                print(f"Returned: item={loan.item_id}, at={loan.returned_at.isoformat()}")
            elif command == "list_items":
                if not app.items:
                    print("No items")
                for item in app.items.values():
                    status = "loaned" if item.is_loaned else "available"
                    print(f"{item.item_id}: {item.name} [{status}]")
            elif command == "list_open_loans":
                open_loans = app.open_loans()
                if not open_loans:
                    print("No open loans")
                for loan in open_loans:
                    print(
                        f"item={loan.item_id}, borrower={loan.borrower_id}, at={loan.loaned_at.isoformat()}"
                    )
            elif command == "list_history":
                history = app.loan_history()
                if not history:
                    print("No loans yet")
                for loan in history:
                    returned = loan.returned_at.isoformat() if loan.returned_at else "OPEN"
                    print(
                        f"item={loan.item_id}, borrower={loan.borrower_id}, loaned={loan.loaned_at.isoformat()}, returned={returned}"
                    )
            elif command in {"exit", "quit"}:
                print("Goodbye")
                break
            else:
                print("Unknown command or invalid arguments. Type 'help'.")
        except Exception as exc:  # CLI boundary
            print(f"Error: {exc}")


if __name__ == "__main__":
    main()
