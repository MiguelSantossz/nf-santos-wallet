from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from repositories.user_repository import InMemoryUserRepository
from repositories.wallet_repository import InMemoryWalletRepository
from services.auth_service import (
    AuthError,
    AuthService,
    AuthSession,
    PBKDF2PasswordHasher,
)
from services.wallet_service import WalletService

try:
    from tabulate import tabulate as _tabulate
except ImportError:
    _tabulate = None


SYSTEM_NAME = "NF SANTOS WALLET V2"


def render_table(headers: list[str], rows: list[list[object]]) -> str:
    if not rows:
        return "(no records)"
    if _tabulate is not None:
        return _tabulate(rows, headers=headers, tablefmt="rounded_grid")
    header_line = " | ".join(headers)
    body_lines = [" | ".join(str(cell) for cell in row) for row in rows]
    return "\n".join([header_line, "-" * len(header_line), *body_lines])


def show_summary(session: AuthSession, wallet_service: WalletService) -> None:
    wallet = wallet_service.get_wallet(session.user_id)
    summary_rows = [[
        session.username,
        session.user_id,
        f"$ {wallet.balance}",
        len(wallet.transactions),
    ]]
    print("\n" + render_table(
        ["Username", "User ID", "Balance", "Transactions"],
        summary_rows,
    ))


def show_statement(session: AuthSession, wallet_service: WalletService) -> None:
    wallet = wallet_service.get_wallet(session.user_id)
    rows = []
    for tx in wallet.transactions:
        rows.append([
            tx.timestamp.strftime("%Y-%m-%d %H:%M:%S UTC"),
            tx.tx_type.value,
            f"$ {tx.total}",
            tx.counterparty or "-",
            f"$ {tx.balance_after}" if tx.balance_after is not None else "-",
        ])
    print(f"\n=== {SYSTEM_NAME} - STATEMENT ===")
    print(render_table(
        ["Timestamp", "Type", "Amount", "Counterparty", "Balance After"],
        rows,
    ))


def main() -> None:
    user_repo = InMemoryUserRepository()
    wallet_repo = InMemoryWalletRepository()

    auth_service = AuthService(
        user_repo,
        PBKDF2PasswordHasher(),
        on_account_deleted=wallet_repo.delete_by_user_id,
    )
    wallet_service = WalletService(wallet_repo, user_repo)

    current_session: AuthSession | None = None

    print(f"=== {SYSTEM_NAME} ===")

    while True:
        if current_session is None:
            print("\n1 - Register")
            print("2 - Login")
            print("3 - Activate account")
            print("0 - Exit")
            choice = input("Select an option: ").strip()

            try:
                if choice == "1":
                    name = input("Full name: ")
                    username = input("Username: ")
                    password = input("Password (min. 8 chars): ")
                    custom_id = input("Custom User ID (optional, press Enter for random): ").strip()
                    user_id = custom_id or None
                    session = auth_service.register(name, username, password, user_id=user_id)
                    wallet_service.create_wallet(session.user_id)
                    current_session = session
                    print(f"\nAccount created and logged in as @{session.username}!")
                    show_summary(current_session, wallet_service)

                elif choice == "2":
                    username = input("Username: ")
                    password = input("Password: ")
                    session = auth_service.login(username, password)
                    try:
                        wallet_service.get_wallet(session.user_id)
                    except ValueError:
                        wallet_service.create_wallet(session.user_id)
                    current_session = session
                    print(f"\nLogged in as @{session.username}")
                    show_summary(current_session, wallet_service)

                elif choice == "3":
                    username = input("Username to activate: ")
                    password = input("Password: ")
                    user = user_repo.get_by_username(username)
                    if user is None or not auth_service._hasher.verify(password, user.password_hash):
                        raise ValueError("Invalid username or password.")
                    auth_service.activate_account(user.id)
                    print(f"\nAccount @{user.username} activated!")

                elif choice == "0":
                    print("Exiting...")
                    break

                else:
                    print("Invalid option.")

            except (AuthError, ValueError, TypeError) as exc:
                print(f"\n[Error] {exc}")

        else:
            print(f"\n--- {SYSTEM_NAME} | Logged in as @{current_session.username} ---")
            print("1 - View summary / balance")
            print("2 - Deposit")
            print("3 - Withdraw")
            print("4 - Transfer (by username)")
            print("5 - View statement")
            print("6 - Change password")
            print("7 - Change username")
            print("8 - Deactivate account")
            print("9 - Permanently delete account")
            print("10 - Logout")
            print("0 - Exit")
            choice = input("Select an option: ").strip()

            try:
                if choice == "1":
                    show_summary(current_session, wallet_service)

                elif choice == "2":
                    amount = input("Deposit amount (e.g., 150.00): ")
                    wallet_service.deposit(current_session.user_id, amount)
                    print("\nDeposit completed!")
                    show_summary(current_session, wallet_service)

                elif choice == "3":
                    amount = input("Withdraw amount (e.g., 50.00): ")
                    wallet_service.withdraw(current_session.user_id, amount)
                    print("\nWithdrawal completed!")
                    show_summary(current_session, wallet_service)

                elif choice == "4":
                    receiver_username = input("Recipient username: ")
                    amount = input("Transfer amount (e.g., 80.00): ")
                    receiver = user_repo.get_by_username(receiver_username)
                    if receiver is None:
                        raise ValueError(f"User '{receiver_username}' not found.")
                    wallet_service.transfer(
                        current_session.user_id,
                        receiver.id,
                        amount,
                    )
                    print(f"\nTransfer to @{receiver.username} completed!")
                    show_summary(current_session, wallet_service)

                elif choice == "5":
                    show_statement(current_session, wallet_service)

                elif choice == "6":
                    current_pw = input("Current password: ")
                    new_pw = input("New password (min. 8 chars): ")
                    auth_service.change_password(current_session.user_id, current_pw, new_pw)
                    print("\nPassword updated!")

                elif choice == "7":
                    new_username = input("New username: ")
                    updated_username = auth_service.change_username(
                        current_session.user_id,
                        new_username,
                    )
                    current_session = AuthSession(
                        user_id=current_session.user_id,
                        username=updated_username,
                    )
                    print(f"\nUsername updated to @{updated_username}!")

                elif choice == "8":
                    auth_service.deactivate_account(current_session.user_id)
                    current_session = None
                    print("\nAccount deactivated.")

                elif choice == "9":
                    confirm = input("Type DELETE to confirm permanent deletion: ").strip()
                    if confirm != "DELETE":
                        print("\nDeletion cancelled.")
                        continue
                    password = input("Confirm your password: ")
                    auth_service.delete_account(current_session.user_id, password)
                    current_session = None
                    print("\nAccount permanently deleted.")

                elif choice == "10":
                    current_session = None
                    print("\nLogged out.")

                elif choice == "0":
                    print("Exiting...")
                    break

                else:
                    print("Invalid option.")

            except (AuthError, ValueError, TypeError) as exc:
                print(f"\n[Error] {exc}")


if __name__ == "__main__":
    main()