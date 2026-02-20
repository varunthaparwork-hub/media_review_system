from app.session.session_manager import create_session, get_user_from_session

def test_session_creation():
    token = create_session(1)
    user_id = get_user_from_session(token)

    assert user_id == 1
