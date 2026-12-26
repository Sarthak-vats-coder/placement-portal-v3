import json

from flask import g, has_request_context
from redis.exceptions import RedisError

from extensions import redis_client


cache_timeout = 300


def _namespace():
    session = getattr(g, "demo_session", None) if has_request_context() else None
    return f"placement:v3:{session or 'live'}"


def _cache_key(key):
    namespace = _namespace()
    # Bind a read and its later cache fill to the same generation. A concurrent
    # writer advances the generation so an older in-flight read cannot republish stale data.
    generation = None
    if has_request_context():
        generation = getattr(g, "cache_generation", None)
    if generation is None:
        generation = redis_client.get(f"{namespace}:generation") or "0"
        if has_request_context():
            g.cache_generation = generation
    return f"{namespace}:{generation}:{key}"


def set_cache(key, value, timeout=cache_timeout):
    try:
        redis_client.setex(_cache_key(key), timeout, json.dumps(value))
    except RedisError:
        pass


def get_cache(key):
    try:
        data = redis_client.get(_cache_key(key))
        return json.loads(data) if data else None
    except (RedisError, ValueError):
        return None


def delete_cache(*keys):
    # Invalidate the namespace after every related write; this keeps dashboards,
    # search results and detail views consistent even when their data overlaps.
    if keys:
        try:
            generation_key = f"{_namespace()}:generation"
            with redis_client.pipeline() as pipe:
                pipe.incr(generation_key).expire(generation_key, cache_timeout * 2)
                pipe.execute()
            if has_request_context():
                g.pop("cache_generation", None)
        except RedisError:
            pass
