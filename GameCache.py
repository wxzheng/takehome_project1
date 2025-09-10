#for caching and generating leaderboard

import redis
import json
from typing import Any, Dict

# Configure Redis connection
cache = redis.Redis(host="localhost", port=6379, db=0, decode_responses=True)

def set_object(key: str, obj: Dict[str, Any], expire: int = None):
    """
    Save a dictionary object in Redis as JSON.
    """
    cache.set(key, json.dumps(obj))
    if expire:
        cache.expire(key, expire)

def get_leaderboard(leaderboard_name, top_n=DEFAULT_TOP):
    return cache.zrange(leaderboard_name, 0, top_n-1, withscores=True)
    
def save_to_leaderboard(leaderboard_name, data):
    cache.zadd(leaderboard_name, data)