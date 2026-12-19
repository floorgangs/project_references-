"""Test đăng nhập (mục 3.H): setup lần đầu, bắt buộc đăng nhập, đăng nhập, đăng xuất, đổi mật khẩu."""
import pytest
from flask import url_for
from werkzeug.security import check_password_hash

import db
from conftest import TEST_PASSWORD, make_app

PUBLIC = {"auth.login", "auth.setup", "static"}


def stored_hash(app):
    conn = db.connect(app.config["DATABASE"])
    value = conn.execute("SELECT password_hash FROM profile").fetchone()[0]
    conn.close()
    return value


@pytest.fixture
def fresh_app(tmp_path):
    """App vừa cài, chưa có mật khẩu (lần chạy đầu)."""
    return make_app(tmp_path, with_password=False)


def test_first_run_sends_everything_to_setup(fresh_app):
    client = fresh_app.test_client()
    for url in ("/", "/workouts/", "/benchmarks/", "/login"):
        response = client.get(url)
        assert response.status_code == 302 and response.headers["Location"] == "/setup", url
    assert client.get("/setup").status_code == 200


@pytest.mark.parametrize("password, confirm, message", [
    ("short", "short", "Password must be at least 8 characters."),
    ("long enough", "different", "The two passwords do not match."),
    ("x" * 129, "x" * 129, "Password must be at most 128 characters."),
])
def test_setup_validates_new_password(fresh_app, password, confirm, message):
    response = fresh_app.test_client().post("/setup", data={"password": password, "confirm": confirm})
    assert response.status_code == 400 and message in response.get_data(as_text=True)
    assert stored_hash(fresh_app) is None


def test_setup_stores_only_a_hash_and_logs_in(fresh_app):
    client = fresh_app.test_client()
    response = client.post("/setup", data={"password": "my secret pass", "confirm": "my secret pass"})
    assert response.status_code == 302 and response.headers["Location"] == "/"
    assert client.get("/").status_code == 200                     # đã đăng nhập
    saved = stored_hash(fresh_app)
    assert "my secret pass" not in saved and check_password_hash(saved, "my secret pass")


def test_setup_is_locked_once_a_password_exists(app, anon_client):
    response = anon_client.post("/setup", data={"password": "attacker-pass", "confirm": "attacker-pass"})
    assert response.status_code == 302 and response.headers["Location"] == "/login"
    assert check_password_hash(stored_hash(app), TEST_PASSWORD)  # mật khẩu cũ không bị ghi đè


def test_every_route_requires_login(app, anon_client):
    """Duyệt mọi route của app (GET và POST); chưa đăng nhập thì đều bị chuyển tới trang login."""
    checked = 0
    for rule in app.url_map.iter_rules():
        if rule.endpoint in PUBLIC:
            continue
        with app.test_request_context():
            url = url_for(rule.endpoint, **{name: 1 for name in rule.arguments})
        method = "GET" if "GET" in rule.methods else "POST"
        response = anon_client.open(url, method=method)
        assert response.status_code == 302, f"{method} {url} returned {response.status_code}"
        assert response.headers["Location"].startswith("/login"), f"{method} {url}"
        checked += 1
    assert checked >= 30   # chỉ để chắc vòng lặp thật sự chạy qua các route


def test_photo_file_requires_login(anon_client):
    response = anon_client.get("/photos/1/file")
    assert response.status_code == 302 and response.headers["Location"].startswith("/login")


def test_wrong_password_is_rejected(anon_client):
    response = anon_client.post("/login", data={"password": "wrong password"})
    assert response.status_code == 400 and "Wrong password." in response.get_data(as_text=True)
    assert anon_client.get("/").status_code == 302                # vẫn chưa đăng nhập


def test_login_returns_to_the_requested_page(anon_client):
    response = anon_client.get("/body/?year=2025")
    assert response.headers["Location"] == "/login?next=/body/?year%3D2025"
    login_page = anon_client.get(response.headers["Location"]).get_data(as_text=True)
    assert 'name="next" value="/body/?year=2025"' in login_page
    response = anon_client.post("/login", data={"password": TEST_PASSWORD, "next": "/body/?year=2025"})
    assert response.headers["Location"] == "/body/?year=2025"


@pytest.mark.parametrize("next_url", ["https://evil.example/x", "//evil.example/x", "/\\evil.example"])
def test_login_ignores_unsafe_next_urls(app, next_url):
    response = app.test_client().post("/login", data={"password": TEST_PASSWORD, "next": next_url})
    assert response.status_code == 302 and response.headers["Location"] == "/"


def test_login_clears_the_old_session(anon_client):
    with anon_client.session_transaction() as sess:
        sess["planted"] = "value from before login"
    anon_client.post("/login", data={"password": TEST_PASSWORD})
    with anon_client.session_transaction() as sess:
        assert "planted" not in sess and sess["logged_in"] is True


def test_logout(client):
    assert client.get("/logout").status_code == 405              # chỉ nhận POST
    response = client.post("/logout")
    assert response.status_code == 302 and response.headers["Location"] == "/login"
    assert client.get("/").headers["Location"].startswith("/login")


def test_change_password(app, client):
    bad = client.post("/account/password", data={"current_password": "nope", "password": "new password 1",
                                                 "confirm": "new password 1"})
    assert bad.status_code == 400 and "Current password is wrong." in bad.get_data(as_text=True)
    good = client.post("/account/password", data={"current_password": TEST_PASSWORD,
                                                  "password": "new password 1", "confirm": "new password 1"})
    assert good.status_code == 302
    assert check_password_hash(stored_hash(app), "new password 1")
    assert app.test_client().post("/login", data={"password": TEST_PASSWORD}).status_code == 400
    assert app.test_client().post("/login", data={"password": "new password 1"}).status_code == 302


def test_security_headers(client):
    response = client.get("/")
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "DENY"
    assert response.headers["Referrer-Policy"] == "same-origin"
