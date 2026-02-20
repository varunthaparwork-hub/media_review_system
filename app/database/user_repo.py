import hashlib
import sqlite3
from app.database.db import get_connection

# This file handles all database operations related to users.
# Returns:
# - True  → User successfully created
# - False → Username already exists
def add_user(name, password):
    conn = get_connection()
    cursor = conn.cursor()

    # Hash the password before storing
    # Why hashing?- If database is compromised,attacker cannot directly see passwords.
    hashed_password = hashlib.sha256(password.encode()).hexdigest()

    try:
        cursor.execute(
            "INSERT INTO users (name, password) VALUES (?, ?)",
            (name, hashed_password)
        )
        conn.commit()
        return True
    
    # Triggered if username already exists
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


# Verify user credentials during login.
# Steps:
# 1. Hash the input password
# 2. Compare with stored hashed password
# 3. If match → return user_id
# 4. If not → return None
def authenticate_user(name, password):
    conn = get_connection()
    cursor = conn.cursor()

    # Hash the password before comparing
    hashed_password = hashlib.sha256(password.encode()).hexdigest()

    cursor.execute(
        "SELECT id FROM users WHERE name=? AND password=?",
        (name, hashed_password)
    )

    user = cursor.fetchone()
    conn.close()

    # Return user ID if found, otherwise None
    return user[0] if user else None
