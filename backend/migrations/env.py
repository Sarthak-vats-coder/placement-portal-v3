from logging.config import fileConfig
from pathlib import Path
from sqlalchemy import create_engine, pool
from alembic import context
from config import Config, BASE_DIR
from models import db

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = db.metadata
url = Config.SQLALCHEMY_DATABASE_URI
if url.startswith('sqlite:///') and not url.startswith('sqlite:////'):
    from sqlalchemy.engine import make_url
    parsed = make_url(url)
    if parsed.database and parsed.database != ':memory:' and not Path(parsed.database).is_absolute():
        url = parsed.set(database=str(BASE_DIR / 'instance' / parsed.database))

if context.is_offline_mode():
    context.configure(url=url, target_metadata=target_metadata, literal_binds=True, dialect_opts={'paramstyle': 'named'})
    with context.begin_transaction():
        context.run_migrations()
else:
    engine = create_engine(url, poolclass=pool.NullPool)
    with engine.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()
    engine.dispose()
