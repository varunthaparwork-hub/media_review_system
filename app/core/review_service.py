# Core Layer - Review Service
# Responsibility:
# - Orchestrate review creation
# - Trigger notifications (Observer Pattern)
# - Invalidate cache when data changes

from app.database.review_repo import add_review
from app.database.notification_repo import get_subscribers
from app.core.subject import MediaSubject
from app.core.observer import NotificationObserver
from app.cache.cache import redis_client
from app.database.db import get_connection


# Fetch reviewer name and media title for notification message.
def get_reviewer_and_media(user_id, media_id):
    conn = get_connection()
    cursor = conn.cursor()

    # Fetch reviewer name
    cursor.execute("SELECT name FROM users WHERE id = ?", (user_id,))
    reviewer = cursor.fetchone()[0]

    # Fetch media title
    cursor.execute("SELECT title FROM media WHERE id = ?", (media_id,))
    media_title = cursor.fetchone()[0]

    conn.close()
    return reviewer, media_title


# Main function responsible for creating a review.
# Responsibilities:
# 1. Insert review into database
# 2. Handle duplicate review cases
# 3. Trigger notification system (Observer Pattern)
# 4. Invalidate cache to maintain consistency
def create_review(user_id, media_id, rating, comment):

    # Step 1: Add review to database
    result = add_review(user_id, media_id, rating, comment)

    # If review failed (e.g., duplicate)
    if result != "SUCCESS":
        return result

    # Step 2: ---- Fetch reviewer name + media title ----
    reviewer, media_title = get_reviewer_and_media(user_id, media_id)

    # Step 3: ---- Observer Pattern ----
    # Get all subscribers for this media except reviewer
    subscribers = get_subscribers(media_id, user_id)

    # Create subject (event source)
    subject = MediaSubject()

    # Attach each subscriber as observer
    for subscriber_id in subscribers:
        observer = NotificationObserver(subscriber_id)
        subject.attach(observer)

    # Create notification message
    message = f"{reviewer} added a {rating}⭐ review for '{media_title}'"

    # Notify All Observer
    subject.notify(message)

    # Invalidate cache
    # Since review data changed:
    # - Weighted ranking must be recalculated
    # - User recommendations may change
    #
    # So we delete related cache keys.
    redis_client.delete("weighted_top_rated")
    redis_client.delete(f"user_recommendation:{user_id}")

    return "SUCCESS"
