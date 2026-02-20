# Core Layer
from app.database.user_repo import add_user, authenticate_user
from app.session.session_manager import create_session, destroy_session


# register_user(name, password)
# Purpose:
# Register a new user into the system.
def register_user(name, password):
    return add_user(name, password)


# login_user(name, password)
# Purpose:
# Authenticate user and create a session token.
def login_user(name, password):
    user_id = authenticate_user(name, password)
    if not user_id:
        return None
    return create_session(user_id)



# logout_user(token)
# Purpose:
# Destroy an existing session.
def logout_user(token):
    destroy_session(token)
