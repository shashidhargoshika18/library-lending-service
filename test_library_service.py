import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from datetime import date, timedelta

import pytest
from library_service import (
    BookNotFoundError,
    LibraryService,
    LoanAlreadyReturnedError,
    LoanNotFoundError,
    NoCopyAvailableError,
)
from models import Book, Copy
from store import BookRepository, CopyRepository, LoanRepository


@pytest.fixture
def setup_library():
    books = BookRepository()
    copies = CopyRepository()
    loans = LoanRepository()
    today = date(2026, 1, 10)
    service = LibraryService(books, copies, loans, today_provider=lambda: today)

    book = Book(title="The Hobbit", author="J.R.R. Tolkien", isbn="9780000000001")
    books.add(book)
    copies.add(Copy(copy_id="COPY-001", book=book))
    return service, books, copies, loans, book, today


def test_successful_checkout_creates_14_day_loan_and_reserves_copy(setup_library):
    service, _, copies, loans, _, today = setup_library

    loan = service.checkout("9780000000001", "Asha")

    assert loan.borrower_name == "Asha"
    assert loan.due_date == today + timedelta(days=14)
    assert loan.returned is False
    assert loan.copy.is_available is False
    assert copies.get("COPY-001").is_available is False
    assert loans.get(loan.loan_id) is loan


def test_checkout_when_no_copies_are_available_raises_error(setup_library):
    service, _, _, _, _, _ = setup_library
    service.checkout("9780000000001", "Asha")

    with pytest.raises(NoCopyAvailableError, match="No available copies"):
        service.checkout("9780000000001", "Ravi")


def test_successful_return_makes_copy_available_again(setup_library):
    service, _, copies, _, _, _ = setup_library
    loan = service.checkout("9780000000001", "Asha")

    returned_loan = service.return_copy(loan.loan_id)

    assert returned_loan.returned is True
    assert copies.get("COPY-001").is_available is True


def test_returning_already_returned_loan_raises_clear_error(setup_library):
    service, _, _, _, _, _ = setup_library
    loan = service.checkout("9780000000001", "Asha")
    service.return_copy(loan.loan_id)

    with pytest.raises(LoanAlreadyReturnedError, match="already been returned"):
        service.return_copy(loan.loan_id)


def test_returning_unknown_loan_raises_not_found(setup_library):
    service, _, _, _, _, _ = setup_library

    with pytest.raises(LoanNotFoundError, match="No loan found"):
        service.return_copy("missing-loan")


def test_checkout_unknown_book_raises_not_found(setup_library):
    service, _, _, _, _, _ = setup_library

    with pytest.raises(BookNotFoundError, match="No book found"):
        service.checkout("unknown-isbn", "Asha")


def test_list_overdue_returns_only_unreturned_past_due_loans(setup_library):
    service, _, copies, _, _, today = setup_library
    first = service.checkout("9780000000001", "Asha")
    first.due_date = today - timedelta(days=1)
    service.return_copy(first.loan_id)

    # Re-add an available copy to allow a second checkout.
    second_copy = Copy(copy_id="COPY-002", book=first.copy.book)
    copies.add(second_copy)
    second = service.checkout("9780000000001", "Ravi")
    second.due_date = today - timedelta(days=2)

    assert service.list_overdue(today) == [second]
