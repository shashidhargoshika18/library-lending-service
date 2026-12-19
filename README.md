# Library Lending Service

A beginner-friendly Python project that models books, physical copies, and lending
loans. It uses dataclasses for the domain model, repository classes for in-memory
storage, and a service layer for business rules. No database or API is required.

## Project layout

```text
library_lending_service/
├── models.py                 # Book, Copy, and Loan dataclasses
├── store.py                  # Repository interfaces and in-memory repositories
├── library_service.py        # Checkout, return, and overdue business logic
├── tests/
│   └── test_library_service.py
└── README.md
```

## Requirements

- Python 3.10 or newer
- pytest

Install pytest:

```bash
python -m pip install pytest
```

## Run the tests

Run from the project root:

```bash
pytest -v
```

## Basic usage

Create a `BookRepository`, `CopyRepository`, and `LoanRepository`, add books and
copies, then pass the repositories to `LibraryService`. The service checks out
an available copy for 14 days and makes it available again when the loan is
returned.

## Design notes

- Repositories own storage and lookup only; they do not enforce lending rules.
- `LibraryService` depends on repository protocols rather than dictionary details.
- `BookRepository` uses ISBN as its key; copy and loan repositories use their IDs.
- `today_provider` makes date-dependent behavior deterministic in tests.
- Returning a loan twice raises `LoanAlreadyReturnedError`.
