# Repository Layer - Review Repository

# This file handles all database operations related to:
# - Adding reviews
# - Computing weighted rankings
# - Generating recommendations
# - Counting total reviews
from app.database.db import get_connection
import time
import sqlite3


# Handles:
# - Duplicate review protection
# - Database lock retry mechanism (concurrency)

# Why retries?
# - During heavy concurrent writes,
#   SQLite may throw "database is locked"
# - We retry after 100ms instead of failing immediately.
def add_review(user_id, media_id, rating, comment, retries=5):
    for attempt in range(retries):
        conn = None
        try:
            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute(
                "INSERT INTO reviews (user_id, media_id, rating, comment) VALUES (?, ?, ?, ?)",
                (user_id, media_id, rating, comment)
            )

            conn.commit()
            return "SUCCESS"

        # Triggered if user already reviewed this media
        except sqlite3.IntegrityError:
            # UNIQUE(user_id, media_id) violation
            return "DUPLICATE"

        # Handle concurrency lock
        except sqlite3.OperationalError as e:
            if "locked" in str(e):
                time.sleep(0.1)  # retry after 100ms
            else:
                raise

        finally:
            if conn:
                conn.close()

    return "FAILED"


# Return top-rated media using weighted ranking algorithm.
# Why not simple average?
# - A movie with 1 rating shouldn't rank above one with 100 ratings.

# Formula Used (IMDb-style):
# WR = (v/(v+m))*R + (m/(v+m))*C
#
# Where:
# - R = average rating for the media
# - v = number of votes
# - m = minimum vote threshold
# - C = global average rating

def get_weighted_top_rated(m=5):
    conn = get_connection()
    cursor = conn.cursor()

    # Global average rating
    cursor.execute("SELECT AVG(rating) FROM reviews")
    C = cursor.fetchone()[0] or 0

    # Fetch all media with their average rating and vote count
    cursor.execute("""
        SELECT media.id, media.title,
               AVG(reviews.rating) as R,
               COUNT(reviews.rating) as v
        FROM media
        LEFT JOIN reviews ON media.id = reviews.media_id
        GROUP BY media.id
    """)

    data = cursor.fetchall()
    conn.close()

    results = []
    for media_id, title, R, v in data:
        R = R or 0
        v = v or 0

        # Weighted rating calculation        
        WR = (v/(v+m))*R + (m/(v+m))*C if (v+m)!=0 else 0
        results.append((media_id, title, round(WR, 2), v))

    results = [r for r in results if r[3] > 0]  # only include movies with votes

    # Sort by weighted score descending
    results.sort(key=lambda x: x[2], reverse=True) 
    return results


# Generate personalized recommendations.
def get_user_recommendations_by_genre(user_id, m=5, limit=5):
    conn = get_connection()
    cursor = conn.cursor()

    # 1️⃣ Find genres user rated highly
    cursor.execute("""
        SELECT DISTINCT media.genre
        FROM reviews
        JOIN media ON reviews.media_id = media.id
        WHERE reviews.user_id = ? AND reviews.rating >= 4
    """, (user_id,))

    liked_genres = [row[0] for row in cursor.fetchall()]

    if not liked_genres:
        conn.close()
        return []

    # 2️⃣ Find media already reviewed
    cursor.execute("""
        SELECT media_id FROM reviews WHERE user_id = ?
    """, (user_id,))
    reviewed_ids = [row[0] for row in cursor.fetchall()]

    # 3️⃣ Global average rating
    cursor.execute("SELECT AVG(rating) FROM reviews")
    C = cursor.fetchone()[0] or 0

    # 4️⃣ Fetch media in liked genres
    query = f"""
        SELECT media.id,
               media.title,
               media.genre,
               AVG(reviews.rating) as R,
               COUNT(reviews.rating) as v
        FROM media
        LEFT JOIN reviews ON reviews.media_id = media.id
        WHERE media.genre IN ({','.join(['?']*len(liked_genres))})
        GROUP BY media.id
    """

    cursor.execute(query, liked_genres)
    media_data = cursor.fetchall()
    conn.close()

    recommendations = []

    for media_id, title, genre, R, v in media_data:

        # Skip already reviewed media
        if media_id in reviewed_ids:
            continue

        R = R or 0
        v = v or 0

        # Skip media with no votes
        if v == 0:
            continue

        WR = (v/(v+m))*R + (m/(v+m))*C if (v+m)!=0 else 0

        recommendations.append(
            (media_id, title, genre, round(WR, 2), v)
        )

    # Sort by weighted score
    recommendations.sort(key=lambda x: x[3], reverse=True)

    return recommendations[:limit]

def get_review_count():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM reviews")
    count = cursor.fetchone()[0]
    conn.close()
    return count
