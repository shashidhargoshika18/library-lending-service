from __future__ import annotations

"""Repository interfaces and simple in-memory implementations."""
from typing import Protocol

from models import Book, Copy, Loan


class BookRepositoryPort(Protocol):
    def add(self, book: Book) -> None: ...
    def get(self, isbn: str) -> Book | None: ...
    def list(self) -> list[Book]: ...


class CopyRepositoryPort(Protocol):
    def add(self, copy: Copy) -> None: ...
    def get(self, copy_id: str) -> Copy | None: ...
    def list(self) -> list[Copy]: ...
    def list_for_book(self, isbn: str) -> list[Copy]: ...


class LoanRepositoryPort(Protocol):
    def add(self, loan: Loan) -> None: ...
    def get(self, loan_id: str) -> Loan | None: ...
    def list(self) -> list[Loan]: ...


class BookRepository:
    """Stores books by ISBN."""
    def __init__(self) -> None:
        self._items: dict[str, Book] = {}

    def add(self, book: Book) -> None:
        if book.isbn in self._items:
            raise ValueError(f"Book with ISBN {book.isbn!r} already exists")
        self._items[book.isbn] = book

    def get(self, isbn: str) -> Book | None:
        return self._items.get(isbn)

    def list(self) -> list[Book]:
        return list(self._items.values())


class CopyRepository:
    """Stores physical copies by copy ID."""
    def __init__(self) -> None:
        self._items: dict[str, Copy] = {}

    def add(self, copy: Copy) -> None:
        if copy.copy_id in self._items:
            raise ValueError(f"Copy {copy.copy_id!r} already exists")
        self._items[copy.copy_id] = copy

    def get(self, copy_id: str) -> Copy | None:
        return self._items.get(copy_id)

    def list(self) -> list[Copy]:
        return list(self._items.values())

    def list_for_book(self, isbn: str) -> list[Copy]:
        return [copy for copy in self._items.values() if copy.book.isbn == isbn]


class LoanRepository:
    """Stores loans by loan ID."""
    def __init__(self) -> None:
        self._items: dict[str, Loan] = {}

    def add(self, loan: Loan) -> None:
        if loan.loan_id in self._items:
            raise ValueError(f"Loan {loan.loan_id!r} already exists")
        self._items[loan.loan_id] = loan

    def get(self, loan_id: str) -> Loan | None:
        return self._items.get(loan_id)

    def list(self) -> list[Loan]:
        return list(self._items.values())
