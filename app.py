from datetime import date

import pandas as pd
import plotly.express as px
import streamlit as st

from database import (
    add_debt,
    add_expense,
    create_table,
    delete_expense,
    get_debts,
    get_expenses,
    get_finances,
    get_monthly_debt_payments,
    record_debt_payment,
    save_finances,
    setup_finances,
    update_expense,
)

st.set_page_config(page_title="Personal Finance Manager", page_icon="💰", layout="wide")
create_table()
setup_finances()

CATEGORIES = ["Food", "Shopping", "Transportation", "Entertainment", "Other"]


def expenses_frame():
    df = pd.DataFrame(get_expenses(), columns=["ID", "Amount", "Category", "Date"])
    if not df.empty:
        df["Date"] = pd.to_datetime(df["Date"])
    return df


st.title("💰 Personal Finance Manager")
st.caption("Track your spending, plan your budget, and pay down debt.")

dashboard_tab, transactions_tab, budget_tab, debt_tab = st.tabs(
    ["📊 Dashboard", "💳 Transactions", "💰 Budget Planner", "🏦 Debt Manager"]
)

with dashboard_tab:
    st.header("Spending Dashboard")
    df = expenses_frame()
    if df.empty:
        st.info("Add an expense in the Transactions tab to see your dashboard.")
    else:
        with st.container(border=True):
            st.subheader("Filters")
            filter_col1, filter_col2 = st.columns(2)
            with filter_col1:
                category_filter = st.selectbox(
                    "Category", ["All"] + sorted(df["Category"].unique()), key="dashboard_category"
                )
            with filter_col2:
                date_range = st.date_input(
                    "Date range",
                    value=(df["Date"].min().date(), df["Date"].max().date()),
                    key="dashboard_dates",
                )

        filtered = df.copy()
        if category_filter != "All":
            filtered = filtered[filtered["Category"] == category_filter]
        if len(date_range) == 2:
            start, end = date_range
            filtered = filtered[filtered["Date"].dt.date.between(start, end)]
        elif len(date_range) == 1:
            st.caption("Choose an end date to apply the date range filter.")

        total = filtered["Amount"].sum()
        count = len(filtered)
        average = total / count if count else 0
        metric1, metric2, metric3 = st.columns(3)
        metric1.metric("Total spending", f"${total:,.2f}")
        metric2.metric("Transactions", f"{count:,}")
        metric3.metric("Average expense", f"${average:,.2f}")

        if filtered.empty:
            st.warning("No expenses match these filters.")
        else:
            chart1, chart2 = st.columns(2)
            by_category = filtered.groupby("Category", as_index=False)["Amount"].sum()
            by_month = filtered.assign(Month=filtered["Date"].dt.strftime("%Y-%m"))
            by_month = by_month.groupby("Month", as_index=False)["Amount"].sum()
            with chart1:
                st.plotly_chart(
                    px.pie(by_category, names="Category", values="Amount", hole=0.45,
                           title="Spending by category"),
                    use_container_width=True,
                )
            with chart2:
                st.plotly_chart(
                    px.bar(by_month, x="Month", y="Amount", title="Monthly spending",
                           labels={"Amount": "Spending ($)"}),
                    use_container_width=True,
                )
        with st.expander("View filtered transactions"):
            st.dataframe(filtered, hide_index=True, use_container_width=True)
            st.download_button(
                "Download filtered CSV", filtered.to_csv(index=False).encode("utf-8"),
                file_name="my_expenses.csv", mime="text/csv",
            )

with transactions_tab:
    st.header("Transactions")
    add_col, manage_col = st.columns(2)
    with add_col:
        st.subheader("Add an expense")
        with st.form("add_expense_form", clear_on_submit=True):
            amount = st.number_input("Amount ($)", min_value=0.01, step=1.0)
            category = st.selectbox("Category", CATEGORIES)
            expense_date = st.date_input("Date", value=date.today())
            if st.form_submit_button("Add expense"):
                add_expense(amount, category, expense_date)
                st.rerun()
    with manage_col:
        st.subheader("Edit or delete")
        expenses = get_expenses()
        if not expenses:
            st.info("Add an expense to manage it here.")
        else:
            options = {f"#{r[0]} · {r[2]} · ${r[1]:,.2f} · {r[3]}": r for r in expenses}
            selected = options[st.selectbox("Choose expense", list(options), key="edit_choice")]
            with st.form("edit_expense_form"):
                edit_amount = st.number_input(
                    "Edit amount ($)", min_value=0.01, value=float(selected[1])
                )
                # Handles legacy categories without crashing the editor.
                choices = list(dict.fromkeys(CATEGORIES + [selected[2]]))
                edit_category = st.selectbox(
                    "Edit category", choices, index=choices.index(selected[2])
                )
                edit_date = st.date_input("Edit date", value=date.fromisoformat(selected[3]))
                save_col, delete_col = st.columns(2)
                save = save_col.form_submit_button("Save changes")
                remove = delete_col.form_submit_button("Delete expense")
                if save:
                    update_expense(selected[0], edit_amount, edit_category, edit_date)
                    st.rerun()
                if remove:
                    delete_expense(selected[0])
                    st.rerun()
    st.subheader("All transactions")
    all_df = expenses_frame()
    st.dataframe(all_df, hide_index=True, use_container_width=True)

with budget_tab:
    st.header("Monthly Budget Planner")
    income, budget = get_finances()
    with st.expander("Set income and monthly spending budget", expanded=income == 0 and budget == 0):
        with st.form("finance_settings_form"):
            new_income = st.number_input("Monthly income ($)", min_value=0.0, value=float(income))
            new_budget = st.number_input("Monthly spending budget ($)", min_value=0.0, value=float(budget))
            if st.form_submit_button("Save budget settings"):
                save_finances(new_income, new_budget)
                st.rerun()

    current_month = date.today().strftime("%Y-%m")
    monthly_spending = sum(row[1] for row in get_expenses() if row[3].startswith(current_month))
    debt_payments = get_monthly_debt_payments(current_month)
    outstanding_debt = sum(row[2] for row in get_debts())
    remaining_budget = budget - monthly_spending
    income_remaining = income - monthly_spending - debt_payments

    st.caption(f"Overview for {date.today():%B %Y}")
    a, b, c = st.columns(3)
    a.metric("Monthly income", f"${income:,.2f}")
    b.metric("Monthly expenses", f"${monthly_spending:,.2f}")
    c.metric("Debt payments this month", f"${debt_payments:,.2f}")
    d, e, f = st.columns(3)
    d.metric("Remaining spending budget", f"${remaining_budget:,.2f}")
    e.metric("Income remaining", f"${income_remaining:,.2f}")
    f.metric("Outstanding debt", f"${outstanding_debt:,.2f}")

    st.subheader("Budget progress")
    if budget > 0:
        used = monthly_spending / budget
        st.progress(min(used, 1.0))
        st.write(f"{used:.1%} of your spending budget used")
        if used > 1:
            st.error("You are over your spending budget.")
        elif used >= 0.8:
            st.warning("You are approaching your budget limit.")
        else:
            st.success("You are within your spending budget.")
    else:
        st.info("Set a budget above to track your monthly spending progress.")
    if income_remaining < 0:
        st.warning("Expenses and debt payments exceed your entered monthly income.")

with debt_tab:
    st.header("Debt Manager")
    with st.expander("Add a new debt", expanded=not bool(get_debts())):
        with st.form("add_debt_form", clear_on_submit=True):
            debt_name = st.text_input("Debt name", placeholder="e.g. Credit Card")
            debt_balance = st.number_input("Outstanding balance ($)", min_value=0.01)
            if st.form_submit_button("Add debt"):
                if debt_name.strip():
                    add_debt(debt_name.strip(), debt_balance)
                    st.rerun()
                else:
                    st.error("Enter a debt name.")

    debts = get_debts()
    if debts:
        debt_df = pd.DataFrame(debts, columns=["ID", "Debt", "Balance"])
        st.metric("Total outstanding", f"${debt_df['Balance'].sum():,.2f}")
        st.dataframe(debt_df, hide_index=True, use_container_width=True)
        active_debts = {f"#{r[0]} · {r[1]} · ${r[2]:,.2f}": r for r in debts if r[2] > 0}
        if active_debts:
            st.subheader("Record a payment")
            chosen = active_debts[st.selectbox("Select debt", list(active_debts))]
            with st.form("debt_payment_form"):
                payment = st.number_input(
                    "Payment amount ($)", min_value=0.01,
                    max_value=float(chosen[2]), value=min(1.0, float(chosen[2]))
                )
                payment_date = st.date_input("Payment date", value=date.today())
                if st.form_submit_button("Record payment"):
                    if record_debt_payment(chosen[0], payment, payment_date):
                        st.rerun()
                    else:
                        st.error("Payment exceeds the debt balance.")
        else:
            st.success("All recorded debts are paid off!")
    else:
        st.info("No debts recorded yet.")
