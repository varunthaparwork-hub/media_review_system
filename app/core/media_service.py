# Core Layer - Media Service

# Right now this file is small,
# but in real-world systems this layer may:
# - Validate input
# - Apply filters
# - Add pagination
# - Add sorting logic
# - Apply access control rules

from app.database.media_repo import search_media_by_title


# Purpose:
# Search media by title.
# What it does:
# - Delegates the actual SQL search to repository layer.
def search_media(title):
    return search_media_by_title(title)
