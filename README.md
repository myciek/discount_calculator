# Discount Calculator

E-commerce discount calculator built with Domain-Driven Design (DDD) in Python.

## Discount types

| Type | Rule | Example |
|------|------|---------|
| Fixed | -X currency | -100 EUR |
| Percentage | -X% | -10% |
| Volume | -X currency if at least N products bought together | -100 EUR if at least 10 products |

Discounts can apply to specific product codes or all products. Only one discount applies per cart line at a time (the best one wins).

## Project structure

```
domain/              # Core business logic
├── value_objects/   # Money, Discount (immutable)
├── entities/        # CartItem (mutable, identity by code)
└── services/        # DiscountCalculator
application/         # Use cases (thin orchestration)
infrastructure/      # Repositories (in-memory storage)
interfaces/          # CLI (interactive + CSV file mode)
tests/               # pytest suite
```

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate     # Windows
pip install -e ".[dev]"
pre-commit install
```

## Usage

**Interactive mode:**
```bash
python interfaces/cli.py
```

**CSV file mode:**
```bash
python interfaces/cli.py --file sample.csv
```

## Tests

```bash
pytest tests/ -v --cov=domain --cov=application
```
