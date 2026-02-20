# This file is responsible for handling caching operations.
# This file implements a simple Cache-Aside pattern.

import redis
import json

# Creating Redis Client
# This connects to the local Redis server.
# host='localhost' → Redis is running on local machine
# port=6379 → Default Redis port
# db=0 → Using database index 0 (Redis supports multiple logical DBs)
redis_client = redis.Redis(host='localhost', port=6379, db=0)


# Fetch data from Redis cache using a given key.
def get_cache(key):
    data = redis_client.get(key) # 1. Ask Redis for value of the key
    return json.loads(data) if data else None #2. If found → convert JSON string back to Python object
                                              #3. # 3. If not found → return None

# Why json.loads?
# Redis stores values as strings (or bytes),
# so we serialize Python objects to JSON when storing,
# and deserialize when retrieving.

def set_cache(key, value):
    redis_client.set(key, json.dumps(value))# 1. Convert Python object to JSON string
                                            # 2. Store it in Redis using provided key

# Why JSON?
# Redis cannot directly store Python objects.
# So we serialize complex data structures.