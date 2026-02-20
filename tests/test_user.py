from app.database.user_repo import add_user, authenticate_user
from app.database.db import get_connection

def test_add_user():
    add_user("TestUser", "password123")

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM users WHERE name=?", ("TestUser",))
    user = cursor.fetchone()
    conn.close()

    assert user is not None
    assert user[0] == "TestUser"


def test_authenticate_user():
    add_user("TestUser", "password123")
    user_id = authenticate_user("TestUser", "password123")
    assert user_id is not None
