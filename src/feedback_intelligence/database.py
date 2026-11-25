import os

from dotenv import load_dotenv
from sqlalchemy import Engine, URL, create_engine
from functools import lru_cache

def get_database_url() -> URL:
    load_dotenv()
    return URL.create(
        drivername="postgresql+psycopg",
        username=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        host="127.0.0.1",
        port=5433,
        database=os.environ["POSTGRES_DB"],
    )

@lru_cache(maxsize=1)
def get_engine() -> Engine:
    return create_engine(get_database_url())
