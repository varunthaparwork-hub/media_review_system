# Core Layer - Recommendation Service -> This file handles personalized recommendation logic.

# What is its responsibility?
# - Fetch genre-based recommendations for a user
# - Use caching (Redis) to improve performance

from app.database.review_repo import get_user_recommendations_by_genre
from app.cache.cache import get_cache, set_cache

# Strategy Used:
# - Cache-Aside Pattern

# Why caching here?
# - Recommendations may involve complex SQL
# - Multiple users may request recommendations frequently
# - Reduces database load significantly
def get_recommendations(user_id):
    """
    Returns genre-based weighted recommendations for a user.
    Uses Redis caching.
    """

    # Unique cache key per user
    # Example: user_recommendation:3
    cache_key = f"user_recommendation:{user_id}"

    # Step 1: Check if recommendation already cached
    cached_data = get_cache(cache_key)

    # If data exists in Redis
    if cached_data:
        # immediately return it (fast path)
        return cached_data

    # Step 2: Fetch from DB if not cached(slow path)
    recommendations = get_user_recommendations_by_genre(user_id)

    # Step 3: Store in cache
    set_cache(cache_key, recommendations)

    # Step 4: Return recommendations
    return recommendations
