# NF Santos Wallet — V2

A modular personal finance and portfolio application built in Python with a layered architecture, domain invariants, and automated unit tests.

## Overview

NF Santos Wallet V2 provides user authentication, account management, wallet cash operations (deposits, withdrawals, transfers, and statements), and an interactive command-line interface formatted with `tabulate`.

### Key Architectural & Security Features
- **Layered Architecture:** Separation across domain models, in-memory repositories, services (`AuthService`, `WalletService`), and the CLI entry point (`app/main.py`).
- **Financial Precision:** Monetary calculations handled safely using `Decimal` and strict domain validation rules.
- **Account Security & Lifecycle:** PBKDF2 password hashing, 5-attempt login lockout for 10 seconds, password and username updates, account activation/deactivation, and permanent account deletion.
- **Testability:** Core domain models, services, repositories, and account security rules verified with `pytest`.

## Current Features

- [x] User registration (with optional custom ID or automatic UUID) and authentication
- [x] 5-failed-login lockout (10-second cooldown) and account status controls (activate/deactivate/delete)
- [x] Password and username update workflows
- [x] Wallet cash operations (deposit, withdrawal, transfer) with transaction statements
- [x] Interactive CLI with `tabulate` summary and statement views
- [ ] Market data lookup, asset quotes, and buy/sell workflows with average cost and P&L tracking

## Future Roadmap

- **Asset Operations:** Asset quotes, buy/sell execution with average cost and P&L, and asset transfers between accounts
- **Financial Calculations:** Dividend tracking, interest accrual, and capital gains tax calculation
- **Persistence:** Database storage with SQLite / PostgreSQL via repository pattern
- **API & Deployment:** REST API layer with FastAPI and containerization with Docker

## Getting Started

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd NF-SANTOS-WALLET-V2
   ```

2. **Create and activate a virtual environment**
   ```bash
   python -m venv .venv
   # Windows
   .venv\Scripts\activate
   # Linux/macOS
   source .venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run tests**
   ```bash
   pytest
   ```

5. **Run the CLI**
   ```bash
   python app/main.py
   ```