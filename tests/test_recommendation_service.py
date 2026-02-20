from app.core.recommendation_service import get_recommendations
from app.database.user_repo import add_user
from app.database.media_repo import add_media
from app.database.review_repo import add_review

def test_recommendations():
    add_user("User3", "pass")
    add_media("Movie3", "movie", "SciFi")

    add_review(1, 1, 5, "Great")

    recs = get_recommendations(1)
    assert recs is not None
