# Database Layer - SQLite Configuration & Initialization

# This file is responsible for:
# - Managing database connection
# - Initializing tables
# - Enabling concurrency settings
# - Clearing cache when DB resets

import os
import sqlite3
from app.cache.cache import redis_client

# Uses environment variable "TEST_DB" if provided.
# Otherwise defaults to "media_reviews.db".
#
# Why?
# - During testing, we can use a separate DB.
# - Prevents test data from polluting production DB.
DATABASE_NAME = os.getenv("TEST_DB", "media_reviews.db")

def get_connection(): # Returns a SQLite database connection.
    # - Waits up to 10 seconds if database is locked.
    # - Important for concurrent writes.
    return sqlite3.connect(DATABASE_NAME, timeout=10)



# Purpose:
# Creates required tables if they don't exist.
# Configures SQLite for concurrency.
# Clears cache to prevent stale data.
def initialize_database():

    # Clearing the cache when initializing the database beacuse old cached data becomes invalid
    # try:
    #     redis_client.flushall()
    # except:
    #     pass

    conn = get_connection()
    cursor = conn.cursor()


    # SQLite Performance & Concurrency Settings
    # WAL Mode (Write-Ahead Logging)
    # - Allows concurrent reads and writes
    # - Essential for multithreading
    cursor.execute("PRAGMA journal_mode=WAL;")

    # NORMAL synchronous mode improves performance
    # while maintaining reasonable durability
    cursor.execute("PRAGMA synchronous=NORMAL;")

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS media (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        type TEXT NOT NULL,
        genre TEXT NOT NULL
    )
    """)


   # UNIQUE(user_id, media_id):
    # - Prevents a user from reviewing same media twice.
    #
    # FOREIGN KEY constraints:
    # - Ensures referential integrity
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS reviews (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        media_id INTEGER,
        rating INTEGER,
        comment TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(user_id, media_id),
        FOREIGN KEY(user_id) REFERENCES users(id),
        FOREIGN KEY(media_id) REFERENCES media(id)
    )
    """)


    # UNIQUE(user_id, media_id):- Prevent duplicate subscriptions
    # Used for notification system
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS subscriptions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        media_id INTEGER NOT NULL,
        UNIQUE(user_id, media_id),
        FOREIGN KEY(user_id) REFERENCES users(id),
        FOREIGN KEY(media_id) REFERENCES media(id)
    )
    """)

    # Create NOTIFICATIONS table
    # Stores notifications generated via Observer Pattern.
    #
    # is_read:
    # - 0 = unread
    # - 1 = read
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS notifications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        message TEXT,
        is_read INTEGER DEFAULT 0
    )
    """)

    # Commiting all changes
    conn.commit()

    # Closing the connection
    conn.close()
