from conftest import login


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
    client.post(
        "/register",
        data={"name": "New Person", "email": "new@example.com", "password": "password123"},
    )
    login(client, "new@example.com", "password123")
    html = client.get("/profile").get_data(as_text=True)

    assert "₹0.00" in html
    assert "No expenses yet." in html
    assert "₹231.54" not in html


def test_stale_session_is_sent_to_login(client):
    with client.session_transaction() as session:
        session["user_id"] = 9999

    response = client.get("/profile")

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/login")
