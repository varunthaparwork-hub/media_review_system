# Error bcz the create_media() is static method
# from app.models.factory import create_media

# def test_factory_movie():
#     media = create_media("movie", "TestMovie", "SciFi")
#     assert media.title == "TestMovie"

from app.models.factory import MediaFactory

def test_factory_movie():
    media = MediaFactory.create_media("movie", "TestMovie")

    assert media.title == "TestMovie"
    assert media.get_type() == "movie"
