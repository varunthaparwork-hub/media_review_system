# This file manages user authentication sessions.
# Responsibilities:
# - Create session tokens
# - Store session data
# - Validate session tokens
# - Destroy sessions (logout)


# Instead of storing sessions in memory,
# we store them as JSON files inside:
#   data/sessions/

# Why file-based sessions?
# - Simple implementation
# - No need for external session store
# - Good for CLI-based application

import json
import os
import uuid

# Get project root directory
BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))
    )
)

# data/sessions path
SESSION_DIR = os.path.join(BASE_DIR, "data", "sessions")

# Ensure sessions directory exists
# exist_ok=True prevents error if folder already exists
os.makedirs(SESSION_DIR, exist_ok=True)


# Create a session token for authenticated user.s
def create_session(user_id):
    token = str(uuid.uuid4()) #Generate Unique token using uuid
    session_path = os.path.join(SESSION_DIR, f"{token}.json") #Create JSON file named <token>.json

    with open(session_path, "w") as f:
        json.dump({"user_id": user_id}, f) #store user_id inside that file

    return token #return token


# Used By cli before protected operations
def get_user_from_session(token):
    session_path = os.path.join(SESSION_DIR, f"{token}.json")

    if not os.path.exists(session_path): # check if session exists?
        return None #if not return None

    with open(session_path, "r") as f: #if session exists
        data = json.load(f) #load json
        return data.get("user_id") #return stored_id


# Logout Functionality
# Why needed?
# - Prevent reuse of session tokens
# - Simulate real logout behavior
def destroy_session(token):
    session_path = os.path.join(SESSION_DIR, f"{token}.json")

    if os.path.exists(session_path):
        os.remove(session_path)
