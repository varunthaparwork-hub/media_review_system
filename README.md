# 🎬 CLI-Based Media Review System

![Python](https://img.shields.io/badge/Python-3.x-blue)
![Redis](https://img.shields.io/badge/Redis-Enabled-red)
![SQLite](https://img.shields.io/badge/SQLite-Database-green)
![Architecture](https://img.shields.io/badge/Architecture-Layered-orange)

---

## 📖 Overview

This project simulates a production-style backend system through a Command Line Interface (CLI) application.

It demonstrates how authentication, caching, concurrency, database design, and software design patterns work together in a scalable architecture.

---

**A modular, production-style CLI application that allows users to:**

- Register and authenticate users securely
- Add Movies, Web Shows, and Songs
- Review Movies, Web Shows, and Songs
- View top-rated media using a Weighted Ranking algorithm (IMDB-style)
- Get personalized recommendations
- Subscribe to media for notifications
- Receive notifications on your subscribed media
- Handle concurrent review submissions (Bulk reviews)
- Use Redis caching for performance optimization
- Run unit test with coverage

**This project demonstrates concepts including:**

- Layered Architecture
- Factory Pattern
- Observer Pattern
- Database design
- Token-Based Authentication
- Redis Caching
- Multithreading
- Session Management
- Weighted Ranking Algorithm(IMDB Style)

---

## 🏛️ Project Architecture

```

media-review-system/
│
├── app/
│   ├── core/               # Business logic & service layer
│   ├── database/           # SQLite repositories (data access layer)
│   ├── cache/              # Redis caching logic
│   ├── session/            # Session management & authentication
│
├── data/                   # Runtime data (not source code)
│   ├── media_reviews.db    # SQLite database file
│   └── sessions/           # Session token storage
│
├── tests/                  # Unit tests
│
├── media_review.py         # CLI entry point
├── requirements.txt        # Project dependencies
└── README.md               # Project documentation

```


## 📂Architecture Layers

### 🗣️1️⃣ CLI Layer - Part of Application that talks to User

- **Resposnsibility**

    - Reads what the user types in the command line
    - Handles all command-line arguments using argparse
    - Checks if command format is correct
    - Sends the request to the right part of the system
    - Contains no business logic
    - Displays the final result

- **Why this matters:**
    Keeping the CLI thin ensures that the application interface can be replaced (e.g., REST API, Web UI) without changing core logic.

### 🧠2️⃣ Core(Service) Layer - Brain of the System

- **Resposnsibility**

    - Handles Login and registeration Logic
    - Decides wheter a review is valid 
    - Calculates the weighted rating like IMDB uses
    - Clears cache when data changes 
    - Triggers notification logic (Observer pattern) when someone reviews
    - Coordinates between database and cache
    - Manages cache invalidation

- **Why this matters:**
    This layer acts as the brain of the system and enforces business rules. For ex: 
    - A user cannot review the same movie twice 
    - Subscribers must be notified when new reviews are added

### 💬3️⃣ Repository Layer - Layer that talks direclty to the database

- **Responsibility**

    - Saves data
    - Fetches Data
    - Update records
    - Runs SQL Queries
    - Only handles data storage and retrieval

- **Why this matters:**
Separating database logic from business logic ensures maintainability and testability. It allows the database engine to be swapped (e.g: SQLite → PostgreSQL) without changing core application logic.

### 🔒4️⃣ Session Layer - Security Guard

- **Responsibility**

    - Creates session tokens when users login
    - Checks if a session token is valid
    - Logs Users out
    - Protect actions like subscribing and reviewing

- **Why this matters:**
This layer enforces access control and demonstrates token-based authentication handling. It ensures secure operations for sensitive actions like reviewing and subscribing.

### ⚡5️⃣ Cache Layer - The Speed Booster

- **Responsibility**

    - Implements Redis-based caching
        - Top-rated media is cached 
        - Recommendations are cached
    - If data changes
        - Cache is cleared 
        - Fresh data is stored again

- **Why this matters:**
Caching reduces database load and improves performance. It demonstrates real-world backend optimization techniques used in scalable systems

---
### 🧩How Everything Works Together: A Example
**When a user adds a review**

1. User runs:
   python media_review.py --review 1 5 "Amazing" --session <TOKEN>

2. CLI Layer:
   - Validates arguments
   - Validates session token

3. Core Layer (review_service):
   - Checks if user already reviewed
   - Applies business rules

4. Repository Layer:
   - Inserts review into SQLite

5. Observer Pattern:
   - Notifies subscribed users

6. Cache Layer:
   - Invalidates:
       weighted_top_rated
       user_recommendation:<user_id>

7. CLI prints success message


## 📌 Project Requirements

**The system must:**

- Allow users to register and log in
- Store different types of media (Movies, Web Shows, Songs)
- Allow users to submit reviews and ratings
- Handle multiple review submissions concurrently
- Provide top-rated media using a fair ranking algorithm
- Provide personalized recommendations
- Notify subscribed users when new reviews are added
- Use proper software design patterns
- Implement caching for performance optimization
- Maintain clean project architecture

## 🚀 How This Project Solves the Problem (Features)    

### 🔐 Authentication & Sessions - Allow Users to Register and Log In

**What I understood:** 
- User Should be able to:
    - Register
    - Login 
    - Use session tokens
    - Perform Actions only if authenticated (Protecting sensitive operations)

**Files that are invloved:** 
- app/core/auth_service.py :  Handles Registeration and login logic
- app/database/user_repo.py :  Stores and validates user data
- app/session/session_manager.py :  Generates and validate session token

**Solution Implemented(Overview):**
- CLI receives --register or --login
- CLI calls auth_service
- auth_service calls user_repo
- On login, session token is created
- Token is required for protected commands like 

---

### 🎞️ Storing Different types of media

**What I understood:** 
- It should support multiple media types:
    - Movies
    - Web Shows
    - Songs
- Different media types should not be handled with messy conditional statements
- Using a scalable structure like Factory Pattern

**Files that are invloved:** 
- app/media/media.py :  Defines Media Entitites
- app/models/factory.py :  Implements Factory Patterns to create media objects
- app/database/media_repo.py :  Saves media into database

**Solution Implemented(Overview):**
- Factory Pattern was used
    - Instead of 
        ```
            if type == "movie":
        ```
    - We implemented:
        ```
            MediaFactory.create_media(type , titile)
        ```     
---

### ⭐Submit Reviews and Ratings 

**What I understood:** 
- User Should be able to:
    - Add Ratings
    - Add Comments 
    - Not Review the same media twice
    - Data integrity must be enforced at Database Level
    - Business Rules must be enforced at service Layer

**Files that are invloved:** 
- app/core/review_service.py : 
- app/database/review_repo.py :

**Solution Implemented(Overview):**
- Database Constraint
    ```
        UNIQUE(user_id , media_id)
    ```
- Service Layer:
    - Calls Repository
    - Checks duplicate
    - Invalidate Cache
    - Triggers Notification    

---

### 🥇Handle Concurrent Review Submissions
**What I understood:** 
- Support multiple review submission simultaneously
- Need concurreny control
- SQLite must allow concurrent writes safely

**Files that are invloved:** 
- media_review.py (Bulk Review Logic) 
- app/database/db.py :

**Solution Implemented(Overview):**
- Used threading.Thread for bulk review
- Enabled SQLite WAL mode:
    ```
        PRAGMA journal_mode = WAL
    ```
- WAL mode allows:
    - Concurrent Reads
    - Safe Writes    

---

### 🏆Fair Ranking Algorithm (Weighted Rating)

**What I understood:**
- Ranking must be fair
- Media with 1 rating should not top the list 
- Simple average is misleading
- Need IMDb-style weighted formula
- SQLite must allow concurrent writes safely

**Files that are invloved:** 
- app/database/review_repo.py :

**Solution Implemented(Overview):**
- Implements IMDb-style weighted ranking:

    ```
    WR = (v / (v + m)) * R + (m / (v + m)) * C
    ```

Where:

- R = average rating for the media
- v = number of votes
- m = minimum votes threshold
- C = global average rating

This prevents low-vote media from unfairly ranking at the top.

---

### 🧾Personalized Recommendations

**What I understood:**
- Recommend media based on user behaviour
- Recommendations should use:
    - User review history
    - Genre preference

**Files that are invloved:** 
- app/core/recommendation_service.py :
- app/core/review_repo.py :

**Solution Implemented(Overview):**
- Identify user's most reviewed genre
- Fetch top-rated media from that genre
- Cache recommendations

---

### 🔔Notifications (Observer Pattern)


**What I understood:**
- Notify subscribed users when new reviews are added
- Notification logic should not be tightly coupled with review logic

**Files that are invloved:** 
- app/core/subject.py :
- app/core/observer.py :
- app/database/notification_repo.py :

**Solution Implemented(Overview):**
- When review is added :
    ```
    review_service -> subject.notify() -> observer.update() -> DB insert
    ```
- This is Observer Pattern;
    - Subject = Review Event
    - Observer = Subscribe User

---

### ⚡Caching (Performance Optimization)

**What I understood:**
- Improve performance for frequently accessed data
- use cache-aside strategy
- Invalidate cache when data changes

**Files that are invloved:** 
- app/cache/cache.py :
- review_service.py (Invalidation)

**Solution Implemented(Overview):**
- Cache Stores:
    - weighted_top_rared
    - user_recommendation:<user_id>
- Flow:
    ```
        Read -> Check Cache
        If Miss -> Fetch DB -> Store in cache
        If Write -> Delete Cache
    ```

## 🛠 Installation

### 1️⃣ Clone Repository

```
git clone <your-repo-url>
cd media-review-system
```

### 2️⃣ Create Virtual Environment

Windows:

```
python -m venv venv
venv\Scripts\activate
```

Mac/Linux:

```
python3 -m venv venv
source venv/bin/activate
```

### 3️⃣ Install Dependencies

```
pip install -r requirements.txt
```

### 4️⃣ Ensure Redis Is Running

Make sure Redis server is running locally before using caching features.

---

## 🧪 Usage Examples

### Register

```
python media_review.py --register Alice 123
```

### Login

```
python media_review.py --login Alice 123
```

Output:

```
Login successful.
Session: <TOKEN>
```

---

### Add Media

```
python media_review.py --add-media "Interstellar" movie SciFi
```

---

### Add Review (Protected)

```
python media_review.py --review 1 5 "Amazing" --session <TOKEN>
```

---

### Subscribe to Media

```
python media_review.py --subscribe 1 --session <TOKEN>
```

---

### View Notifications

```
python media_review.py --notifications --session <TOKEN>
```

---

### View Top Rated

```
python media_review.py --top-rated
```

---

### Bulk Review (Multithreading)

```
python media_review.py --bulk-review reviews.txt
```

Format of `reviews.txt`:

```
user_id,media_id,rating,comment
```

---

## 📈 Future Improvements

- Session expiration (TTL)
- Role-based access control (admin/user)
- REST API version (FastAPI)
- Docker containerization



<!-- 
## 🏁 Conclusion

This project demonstrates strong backend architecture skills including modular design, authentication systems, caching strategies, concurrency handling, and design pattern implementation.

It is structured to scale into a full REST API service or microservice-based architecture. -->
