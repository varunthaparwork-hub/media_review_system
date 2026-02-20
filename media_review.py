# This file is the interface layer of the system.
#
# Responsibilities:
# - Parse command line arguments (argparse)
# - Validate basic input
# - Call appropriate service layer functions
# - Display output to user
#

import argparse #Parse command line arguments
import logging
import time
from threading import Thread

# Importing necessary modules from different layers
from app.database.db import initialize_database
from app.database.media_repo import add_media, list_media
from app.database.review_repo import get_weighted_top_rated, get_review_count
from app.database.notification_repo import subscribe_media, get_notifications
from app.core.auth_service import register_user, login_user, logout_user
from app.core.review_service import create_review
from app.core.recommendation_service import get_recommendations
from app.core.media_service import search_media
from app.session.session_manager import get_user_from_session
from app.cache.cache import get_cache, set_cache


# ---------------- LOGGING CONFIG ---------------- #
# Used only for bulk-review performance measurement.
# Logs execution time into a file.


logging.basicConfig(
    filename="logs/bulk_performance.log",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    force=True
)

logger = logging.getLogger(__name__)


# ---------------- MAIN ---------------- # 
# CLI EXECUTION STARTS FROM HERE

def main():

    # Initialize database & tables if not exists
    # Also clears cache during initialization
    initialize_database()

    # Create argument parser
    parser = argparse.ArgumentParser()

    # -------- Authentication Commands --------
    parser.add_argument("--register", nargs=2)
    parser.add_argument("--login", nargs=2)
    parser.add_argument("--logout", action="store_true")
    parser.add_argument("--session")

    # -------- Media Commands --------
    parser.add_argument("--add-media", nargs=3)
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--top-rated", action="store_true")

    # -------- Review Commands --------
    parser.add_argument("--review", nargs=3)
    parser.add_argument("--subscribe")
    parser.add_argument("--notifications", action="store_true")

    # -------- Recommendation and Search --------
    parser.add_argument("--recommend", action="store_true")
    parser.add_argument("--search", metavar="title")

    # -------- Multithreading Bulk Review --------
    parser.add_argument("--bulk-review", metavar="file")

    args = parser.parse_args()

    # ---------------- REGISTER ---------------- #

    if args.register:
        success = register_user(*args.register)
        print("User registered successfully 😁" if success else "Username already exists 😫")
        return

    # ---------------- LOGIN ---------------- #

    if args.login:
        token = login_user(*args.login)
        if token:
            print("Login successful 💯💯")
            print("Session:", token)
        else:
            print("Invalid credentials 🙂‍↔")
        return

    # ---------------- LOGOUT ---------------- #

    if args.logout:
        logout_user(args.session)
        print("Logged out 👋👋")
        return

    # ---------------- ADD MEDIA ---------------- #

    if args.add_media:
        add_media(*args.add_media)
        print("Media added 🎬")
        return

    # ---------------- LIST MEDIA ---------------- #

    if args.list:
        for m in list_media():
            print(m)
        return

    # ---------------- ADD REVIEW(Protected Action) ---------------- #

    if args.review:
        user = get_user_from_session(args.session)
        if not user:
            print("Invalid session ❌❌")
            return

        media_id, rating, comment = args.review

        # Delegates result to Service Layer
        result = create_review(user, int(media_id), int(rating), comment)

        if result == "SUCCESS":
            print("Review added successfully 😉")
        elif result == "DUPLICATE":
            print("❌ You have already reviewed this media.")
        else:
            print("⚠ Failed to add review ⛔")

        return

    # ---------------- SUBSCRIBE ---------------- #

    if args.subscribe:
        user = get_user_from_session(args.session)
        if not user:
            print("Invalid session ❌")
            return

        media_id = int(args.subscribe)
        print("🔔Subscribing:", user, media_id)
        subscribe_media(user, media_id)
        print("Subscribed 🔔")
        return

    # ---------------- NOTIFICATIONS ---------------- #

    if args.notifications:
        user = get_user_from_session(args.session)
        if not user:
            print("Invalid session ❌")
            return

        notes = get_notifications(user)

        if not notes:
            print("No new notifications 🔔")
        else:
            for (message,) in notes:
                print("🔔", message)

        return

    # ---------------- TOP RATED (Cache-Aside Pattern) ---------------- #

    if args.top_rated:

        # Try fetching from cache first
        cached = get_cache("weighted_top_rated")

        if cached:
            data = cached
            print("⚡ Fetched from CACHE")
        else:
            print("📂 Fetched from DATABASE")
            data = get_weighted_top_rated()
            set_cache("weighted_top_rated", data)

        for row in data:
            print(row)

        return

    # ---------------- RECOMMENDATIONS ---------------- #

    if args.recommend:
        user = get_user_from_session(args.session)
        if not user:
            print("Invalid session 🥲")
            return

        cache_key = f"user_recommendation:{user}"
        cached = get_cache(cache_key)

        if cached:
            recommendations = cached
            print("⚡ Recommendations fetched from CACHE")
        else:
            print("📂 Recommendations fetched from DATABASE")
            recommendations = get_recommendations(user)
            set_cache(cache_key, recommendations)

        if not recommendations:
            print("No recommendations available 😆")
        else:
            for media_id, title, genre, score, votes in recommendations:
                print(f"ID: {media_id} | Title: {title} | Genre: {genre} | Score: {score} | Votes: {votes}")

        return

    # ---------------- SEARCH ---------------- #

    if args.search:
        results = search_media(args.search)

        if not results:
            print("No media found 😶‍🌫️")
        else:
            for media_id, title, media_type, genre in results:
                print(f"ID: {media_id} | Title: {title} | Type: {media_type} | Genre: {genre}")

        return

    # ---------------- BULK REVIEW (Multithreading) ---------------- #

    if args.bulk_review:
        with open(args.bulk_review, "r") as f:
            lines = f.readlines()

        logger.info("Bulk review process started")
        start_time = time.time()

        threads = []

        for line in lines:
            user_id, media_id, rating, comment = line.strip().split(",")

            t = Thread(
                target=create_review,
                args=(int(user_id), int(media_id), int(rating), comment)
            )
            threads.append(t)
            t.start()

        # Waiting for all threads to finish 
        for t in threads:
            t.join()

        end_time = time.time()
        total_time = round(end_time - start_time, 3)

        logger.info("Bulk review process completed")
        logger.info(f"Total reviews processed: {len(lines)}")
        logger.info(f"Total time taken: {total_time} seconds")
        logger.info(f"Average time per review: {round(total_time/len(lines), 5)} seconds")

        print("Bulk reviews added successfully 🚀")
        print("Review count:", get_review_count())

        return


# Application Entry Point
if __name__ == "__main__":
    main()
