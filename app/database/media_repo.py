# Repository Layer - Media Repository

# Responsibility:
# - Insert media into database
# - Retrieve media list
# - Search media by title


from app.database.db import get_connection


# Insert a new media record into the database.
def add_media(title, media_type, genre):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        # Why parameterized query (?, ?, ?)?
        # - Prevents SQL injection
        # - Safer database practice
        "INSERT INTO media (title, type, genre) VALUES (?, ?, ?)",
        (title, media_type, genre)
    )
    # If we remove commit():
    # - Data will not persist in database.
    conn.commit()
    conn.close() #Free Conection

# - CLI --list command
def list_media():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM media")
    data = cursor.fetchall()
    conn.close()
    return data


# Search media using partial title match.
def search_media_by_title(title):
    conn = get_connection()
    cursor = conn.cursor()

    # Why LOWER(title) LIKE LOWER(?)- Makes search case-insensitive
    cursor.execute("""
        SELECT id, title, type, genre
        FROM media
        WHERE LOWER(title) LIKE LOWER(?)
    """, (f"%{title}%",))

    results = cursor.fetchall()
    conn.close()
    return results

