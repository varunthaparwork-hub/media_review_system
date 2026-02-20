from app.database.media_repo import add_media, list_media

def test_add_media():
    add_media("TestMovie", "movie", "SciFi")
    media = list_media()

    titles = [m[1] for m in media]
    assert "TestMovie" in titles
