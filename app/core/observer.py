# Core Layer - Observer Pattern Implementation
# This file implements the Observer Design Pattern.
#
# Why do we need Observer Pattern here?
# - When a new review is added,
#   subscribed users must be notified
# 
# Subject → Observers

from app.database.notification_repo import insert_notification


# Base Observer Class
# ------------------------------------------------------------
# This acts as an interface (abstract behavior).
#
# Any class that wants to receive notifications
# must implement the update() method.
#
# Why NotImplementedError?
# - Forces subclasses to define their own logic.
# - Prevents accidental misuse.
class Observer:
    def update(self, message):
        raise NotImplementedError("Subclasses must implement update()")


# NotificationObserver Class
# ------------------------------------------------------------
# This is a concrete implementation of Observer.
#
# Purpose:
# - When notified, it inserts a notification into DB
#
# Each instance represents:
# - One subscribed user
#
# Flow:
# 1. Subject calls observer.update(message)
# 2. update() stores notification in database
class NotificationObserver(Observer):
    def __init__(self, user_id):
        self.user_id = user_id

    def update(self, message):
        insert_notification(self.user_id, message)
