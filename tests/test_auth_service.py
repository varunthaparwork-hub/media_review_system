from app.core.auth_service import register_user, login_user
import uuid

def test_register_and_login():
    username = "User_" + str(uuid.uuid4())[:8]

    success = register_user(username, "123")
    assert success is True

    token = login_user(username, "123")
    assert token is not None
