from enum import Enum
from uuid import uuid4


# =========================
# MODELS
# =========================

class User:
    def __init__(self, name):
        self.id = str(uuid4())
        self.name = name

    def __repr__(self):
        return self.name


class SplitType(Enum):
    EQUAL = "EQUAL"
    EXACT = "EXACT"
    PERCENT = "PERCENT"


class Expense:
    def __init__(self, description, amount, paid_by, splits, split_type):
        self.description = description
        self.amount = amount
        self.paid_by = paid_by
        self.splits = splits
        self.split_type = split_type


# =========================
# BALANCE SHEET
# =========================

class BalanceSheet:
    def __init__(self):
        self.balances = {}  # balances[A][B] => B owes A

    def add_balance(self, lender, borrower, amount):
        if lender.id not in self.balances:
            self.balances[lender.id] = {}
        self.balances[lender.id][borrower.id] = \
            self.balances[lender.id].get(borrower.id, 0) + round(amount, 2)


# =========================
# EXPENSE SERVICE
# =========================

class ExpenseService:
    def __init__(self, balance_sheet):
        self.balance_sheet = balance_sheet

    def add_expense(self, expense):
        if expense.split_type == SplitType.EQUAL:
            self.equal_split(expense)
        elif expense.split_type == SplitType.EXACT:
            self.exact_split(expense)
        elif expense.split_type == SplitType.PERCENT:
            self.percent_split(expense)

    def equal_split(self, expense):
        share = expense.amount / len(expense.splits)
        for user in expense.splits:
            if user != expense.paid_by:
                self.balance_sheet.add_balance(expense.paid_by, user, share)

    def exact_split(self, expense):
        for user, amt in expense.splits.items():
            if user != expense.paid_by:
                self.balance_sheet.add_balance(expense.paid_by, user, amt)

    def percent_split(self, expense):
        for user, pct in expense.splits.items():
            share = expense.amount * pct / 100
            if user != expense.paid_by:
                self.balance_sheet.add_balance(expense.paid_by, user, share)


# =========================
# BALANCE VIEW
# =========================

class BalanceView:
    def show_balances(self, users, balance_sheet):
        print("\n--- BALANCES ---")
        for user in users.values():
            owes = {}
            owed_by = {}
            for lender_id, borrowers in balance_sheet.balances.items():
                for borrower_id, amt in borrowers.items():
                    if borrower_id == user.id:
                        owes[users_by_id[lender_id].name] = amt
                    if lender_id == user.id:
                        owed_by[users_by_id[borrower_id].name] = amt
            print(f"\n{user.name}")
            print("  Owes    :", owes)
            print("  Owed By :", owed_by)


# =========================
# MAIN PROGRAM
# =========================

def main():
    global users_by_id

    users = {}
    users_by_id = {}
    balance_sheet = BalanceSheet()
    expense_service = ExpenseService(balance_sheet)
    balance_view = BalanceView()

    print("\n=== Expense Sharing Application ===")

    # CREATE USERS
    n = int(input("Enter number of users: "))
    for _ in range(n):
        name = input("Enter user name: ").strip()
        user = User(name)
        users[name] = user
        users_by_id[user.id] = user

    while True:
        print("\n1. Add Expense")
        print("2. Show Balances")
        print("3. Exit")

        choice = input("Choose option: ").strip()

        if choice == "1":
            print("\nAvailable users:", ", ".join(users.keys()))

            desc = input("Expense description: ").strip()
            amount = float(input("Total amount: "))

            # VALIDATED PAYER INPUT
            while True:
                payer = input("Paid by (user name): ").strip()
                if payer in users:
                    paid_by = users[payer]
                    break
                print("❌ Invalid user. Choose from:", ", ".join(users.keys()))

            # SPLIT TYPE
            while True:
                split_type = input("Split type (EQUAL / EXACT / PERCENT): ").upper()
                if split_type in ["EQUAL", "EXACT", "PERCENT"]:
                    break
                print("❌ Invalid split type")

            splits = {}

            if split_type == "EQUAL":
                for u in users.values():
                    splits[u] = 0

            elif split_type == "EXACT":
                total = 0
                print("Enter exact amount for each user:")
                for u in users.values():
                    amt = float(input(f"{u.name}: "))
                    splits[u] = amt
                    total += amt
                if total != amount:
                    print("❌ Sum must equal total amount")
                    continue

            elif split_type == "PERCENT":
                total = 0
                print("Enter percentage for each user:")
                for u in users.values():
                    pct = float(input(f"{u.name}: "))
                    splits[u] = pct
                    total += pct
                if total != 100:
                    print("❌ Percentages must total 100")
                    continue

            expense = Expense(desc, amount, paid_by, splits, SplitType[split_type])
            expense_service.add_expense(expense)
            print("✅ Expense added successfully")

        elif choice == "2":
            balance_view.show_balances(users, balance_sheet)

        elif choice == "3":
            print("Exiting...")
            break

        else:
            print("❌ Invalid option")


if __name__ == "__main__":
    main()
