# Repository Layer - Notification Repository

# This file handles all database operations related to:
# - Subscriptions
# - Notifications


# Responsibilities:
# - Store user subscriptions
# - Insert notifications triggered by Observer pattern
# - Retrieve unread notifications
# - Mark notifications as read


# This file does NOT decide when to notify.
# It only stores and retrieves notification data.

from app.database.db import get_connection


# Subscribe a user to specific media
def subscribe_media(user_id, media_id):
    conn = get_connection()
    cursor = conn.cursor()
    # INSERT OR IGNORE:
    # - Prevents duplicate subscriptions.
    # - If user already subscribed, nothing happens.

    # If we didn't use INSERT OR IGNORE:
    # - Duplicate subscriptions could occur
    # - Multiple notifications per review
    cursor.execute(
        "INSERT OR IGNORE INTO subscriptions (user_id, media_id) VALUES (?, ?)",
        (user_id, media_id)
    )
    conn.commit()
    conn.close()


# Insert a notification into database. - called by NotificationObserver.update()
# This is part of Observer Pattern.
def insert_notification(user_id, message):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO notifications (user_id, message) VALUES (?, ?)",
        (user_id, message)
    )

    conn.commit()
    conn.close()
    

# Fetch all users subscribed to a media.# Excludes :# - The reviewer themselves
def get_subscribers(media_id, reviewer_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT user_id FROM subscriptions WHERE media_id=? AND user_id!=?",
        (media_id, reviewer_id)
    )

    subscribers = [row[0] for row in cursor.fetchall()]
    conn.close()
    return subscribers


# Retrieve unread notifications for a user.

# Steps:
# 1. Fetch all unread notifications
# 2. Mark them as read
# 3. Return them

def get_notifications(user_id):
    conn = get_connection()
    cursor = conn.cursor()

    # Fetch unread notifications
    cursor.execute(
        "SELECT message FROM notifications WHERE user_id=? AND is_read=0",
        (user_id,)
    )
    data = cursor.fetchall()

    # Mark notifications as read
    cursor.execute(
        "UPDATE notifications SET is_read=1 WHERE user_id=?",
        (user_id,)
    )

    conn.commit()
    conn.close()

    return data
