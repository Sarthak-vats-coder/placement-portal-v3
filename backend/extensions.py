from flask import g, has_app_context
from flask_sqlalchemy import SQLAlchemy
from flask_sqlalchemy.session import Session
import redis
import sqlite3
from sqlalchemy import event
from sqlalchemy.engine import Engine

from config import Config


@event.listens_for(Engine, "connect")
def enable_sqlite_foreign_keys(connection, _record):
    if isinstance(connection, sqlite3.Connection):
        connection.execute("PRAGMA foreign_keys=ON")


class RoutingSession(Session):
    def get_bind(self, mapper=None, clause=None, bind=None, **kwargs):
        if has_app_context() and getattr(g, "demo_session", None):
            from demo import get_demo_engine

            return get_demo_engine()
        return super().get_bind(mapper=mapper, clause=clause, bind=bind, **kwargs)


db = SQLAlchemy(session_options={"class_": RoutingSession})

redis_client = redis.Redis.from_url(
    Config.REDIS_URL, decode_responses=True, socket_connect_timeout=0.3, socket_timeout=0.5
)
