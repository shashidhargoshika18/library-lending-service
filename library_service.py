"""Application services and lending business rules."""
from datetime import date, timedelta
from typing import Callable
from uuid import uuid4

from models import Loan
from store import BookRepositoryPort, CopyRepositoryPort, LoanRepositoryPort


class NoCopyAvailableError(Exception):
    """Raised when a book has no available physical copies."""


class BookNotFoundError(Exception):
    """Raised when the requested ISBN is not in the catalogue."""


class LoanNotFoundError(Exception):
    """Raised when a loan ID does not exist."""


class LoanAlreadyReturnedError(Exception):
    """Raised when a returned loan is returned a second time."""


class LibraryService:
    def __init__(
        self,
        books: BookRepositoryPort,
        copies: CopyRepositoryPort,
        loans: LoanRepositoryPort,
        today_provider: Callable[[], date] = date.today,
    ) -> None:
        self._books = books
        self._copies = copies
        self._loans = loans
        self._today = today_provider

    def checkout(self, isbn: str, borrower_name: str) -> Loan:
        book = self._books.get(isbn)
        if book is None:
            raise BookNotFoundError(f"No book found with ISBN {isbn!r}")
        if not borrower_name.strip():
            raise ValueError("borrower_name must not be empty")

        available_copy = next(
            (copy for copy in self._copies.list_for_book(isbn) if copy.is_available),
            None,
        )
        if available_copy is None:
            raise NoCopyAvailableError(f"No available copies for ISBN {isbn!r}")

        available_copy.is_available = False
        loan = Loan(
            loan_id=str(uuid4()),
            copy=available_copy,
            borrower_name=borrower_name.strip(),
            due_date=self._today() + timedelta(days=14),
        )
        self._loans.add(loan)
        return loan

    def return_copy(self, loan_id: str) -> Loan:
        loan = self._loans.get(loan_id)
        if loan is None:
            raise LoanNotFoundError(f"No loan found with ID {loan_id!r}")
        if loan.returned:
            raise LoanAlreadyReturnedError(f"Loan {loan_id!r} has already been returned")

        loan.returned = True
        loan.copy.is_available = True
        return loan

    def list_overdue(self, today: date | None = None) -> list[Loan]:
        """Return unreturned loans whose due date is before today."""
        check_date = today if today is not None else self._today()
        return [
            loan for loan in self._loans.list()
            if not loan.returned and loan.due_date < check_date
        ]
