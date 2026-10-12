
import sqlite3

# Connect to the database
def get_connection():
    return sqlite3.connect("expenses.db")


# Create a table to store expenses
def create_table():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            date TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# Save a new expense
def add_expense(amount, category, date):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO expenses (amount, category, date) VALUES (?, ?, ?)",
        (amount, category, str(date))
    )

    conn.commit()
    conn.close()


# Retrieve all saved expenses
def get_expenses():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM expenses ORDER BY date DESC, id DESC"
    )

    expenses = cursor.fetchall()
    conn.close()

    return expenses

# Update an existing expense
def update_expense(expense_id, amount, category, date):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        UPDATE expenses
        SET amount = ?, category = ?, date = ?
        WHERE id = ?
        """,
        (amount, category, str(date), expense_id)
    )

    conn.commit()
    conn.close()


# Delete an existing expense
def delete_expense(expense_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM expenses WHERE id = ?",
        (expense_id,)
    )

    conn.commit()
    conn.close()


# -----------------------------
# Income and Budget
# -----------------------------

def setup_finances():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS finance_settings (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                monthly_income REAL NOT NULL DEFAULT 0,
                monthly_budget REAL NOT NULL DEFAULT 0
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS debts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                balance REAL NOT NULL CHECK (balance >= 0)
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS debt_payments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                debt_id INTEGER NOT NULL,
                amount REAL NOT NULL,
                payment_date TEXT NOT NULL
            )
        """)

        conn.execute("""
            INSERT OR IGNORE INTO finance_settings
            (id, monthly_income, monthly_budget)
            VALUES (1, 0, 0)
        """)


def save_finances(income, budget):
    with get_connection() as conn:
        conn.execute("""
            UPDATE finance_settings
            SET monthly_income = ?, monthly_budget = ?
            WHERE id = 1
        """, (income, budget))


def get_finances():
    with get_connection() as conn:
        return conn.execute("""
            SELECT monthly_income, monthly_budget
            FROM finance_settings WHERE id = 1
        """).fetchone()


# -----------------------------
# Debt Tracking
# -----------------------------

def add_debt(name, balance):
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO debts (name, balance)
            VALUES (?, ?)
        """, (name, balance))


def get_debts():
    with get_connection() as conn:
        return conn.execute("""
            SELECT id, name, balance
            FROM debts ORDER BY id
        """).fetchall()


def record_debt_payment(debt_id, amount, payment_date):
    with get_connection() as conn:
        cursor = conn.execute("""
            UPDATE debts
            SET balance = balance - ?
            WHERE id = ? AND balance >= ?
        """, (amount, debt_id, amount))

        if cursor.rowcount != 1:
            return False

        conn.execute("""
            INSERT INTO debt_payments
            (debt_id, amount, payment_date)
            VALUES (?, ?, ?)
        """, (debt_id, amount, str(payment_date)))

        return True


def get_monthly_debt_payments(month):
    with get_connection() as conn:
        result = conn.execute("""
            SELECT COALESCE(SUM(amount), 0)
            FROM debt_payments
            WHERE substr(payment_date, 1, 7) = ?
        """, (month,)).fetchone()

        return result[0]
