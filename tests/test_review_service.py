import uuid
from app.database.user_repo import add_user
from app.database.media_repo import add_media
from app.database.db import get_connection
from app.core.review_service import create_review

def test_create_review_service():
    username = "User_" + uuid.uuid4().hex[:6]
    moviename = "Movie_" + uuid.uuid4().hex[:6]

    add_user(username, "pass")
    add_media(moviename, "movie", "Action")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT id FROM users WHERE name=?", (username,))
    user_id = cursor.fetchone()[0]

    cursor.execute("SELECT id FROM media WHERE title=?", (moviename,))
    media_id = cursor.fetchone()[0]

    conn.close()

    result = create_review(user_id, media_id, 5, "Great!")

    assert result == "SUCCESS"
