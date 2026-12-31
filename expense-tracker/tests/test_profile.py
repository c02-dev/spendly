import re

from conftest import login
from database.db import (
    get_category_totals,
    get_db,
    get_expense_summary,
    get_user_by_email,
)


def register_and_login(client, email="new@example.com"):
    """Sign in as a new user with no expenses. Returns the user id."""
    client.post(
        "/register",
        data={"name": "New Person", "email": email, "password": "password123"},
    )
    login(client, email, "password123")
    return get_user_by_email(email)["id"]


def add_expenses(user_id, *rows):
    """Insert (amount, category, date, description) rows for this user."""
    conn = get_db()
    try:
        conn.executemany(
            "INSERT INTO expenses (user_id, amount, category, date, description) "
            "VALUES (?, ?, ?, ?, ?)",
            [(user_id, *row) for row in rows],
        )
        conn.commit()
    finally:
        conn.close()


def test_signed_out_is_sent_to_login(client):
    response = client.get("/profile")

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/login")
    assert "Please sign in to continue." in client.get("/login").get_data(as_text=True)


def test_demo_user_sees_own_summary(client):
    login(client)
    html = client.get("/profile").get_data(as_text=True)

    assert "demo@spendly.com" in html
    assert "₹231.54" in html
    assert '<span class="stat-value">8</span>' in html
    assert '<span class="stat-value">Bills</span>' in html


def test_new_user_sees_only_empty_summary(client):
    register_and_login(client)
    html = client.get("/profile").get_data(as_text=True)

    assert "₹0.00" in html
    assert "No expenses yet." in html
    assert "₹231.54" not in html
    assert "Spending by category" not in html
    assert "Recent expenses" not in html
    assert "Groceries" not in html


def test_demo_user_sees_expenses_and_breakdown(client):
    login(client)
    html = client.get("/profile").get_data(as_text=True)

    breakdown = re.findall(
        r'category-name">(.*?)</span>.*?category-amount">(.*?)</span>', html, re.S
    )
    assert breakdown == [
        ("Bills", "₹85.00"),
        ("Shopping", "₹49.90"),
        ("Food", "₹44.90"),
        ("Health", "₹24.99"),
        ("Entertainment", "₹15.00"),
        ("Other", "₹8.00"),
        ("Transport", "₹3.75"),
    ]
    assert html.count('<td class="expense-date">') == 8
    assert html.index("Groceries") < html.index("Lunch at cafe")
    assert "<td>—</td>" in html
    assert "None" not in html


def test_only_ten_newest_expenses_are_listed_but_all_are_counted(client):
    user_id = register_and_login(client)
    add_expenses(
        user_id, *[(10, "Food", f"2026-01-{n:02}", f"item-{n:02}") for n in range(1, 12)]
    )
    html = client.get("/profile").get_data(as_text=True)

    listed = re.findall(r"item-\d\d", html)
    assert listed == [f"item-{n:02}" for n in range(11, 1, -1)]
    assert '<span class="stat-value">11</span>' in html
    assert '<span class="category-amount">₹110.00</span>' in html


def test_same_day_expenses_show_latest_added_first(client):
    user_id = register_and_login(client)
    add_expenses(
        user_id,
        (1, "Food", "2026-01-01", "added-first"),
        (1, "Food", "2026-01-01", "added-second"),
    )
    html = client.get("/profile").get_data(as_text=True)

    assert html.index("added-second") < html.index("added-first")


def test_top_category_matches_breakdown_on_a_tie(client):
    user_id = register_and_login(client)
    add_expenses(
        user_id,
        (20, "Transport", "2026-01-01", None),
        (20, "Bills", "2026-01-02", None),
    )

    assert get_category_totals(user_id)[0]["category"] == "Bills"
    assert get_expense_summary(user_id)["top_category"] == "Bills"


def test_description_is_escaped(client):
    user_id = register_and_login(client)
    add_expenses(user_id, (1, "Food", "2026-01-01", "<script>alert(1)</script>"))
    html = client.get("/profile").get_data(as_text=True)

    assert "<script>alert(1)" not in html
    assert "&lt;script&gt;alert(1)" in html


def test_stale_session_is_sent_to_login(client):
    with client.session_transaction() as session:
        session["user_id"] = 9999

    response = client.get("/profile")

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/login")
