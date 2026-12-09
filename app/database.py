from threading import Lock
from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, declarative_base, sessionmaker

from app.config import settings

Base = declarative_base()


class Database:
    _instance = None
    _instance_lock = Lock()

    def __new__(cls, database_url: str):
        with cls._instance_lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
                cls._instance._init_lock = Lock()
        return cls._instance

    def __init__(self, database_url: str):
        with self._init_lock:
            if getattr(self, "_initialized", False):
                if self.database_url != database_url:
                    raise RuntimeError("Database singleton is already configured.")
                return

            connect_args = (
                {"check_same_thread": False}
                if database_url.startswith("sqlite")
                else {}
            )
            self.database_url = database_url
            self.engine = create_engine(database_url, connect_args=connect_args)
            self.session_factory = sessionmaker(
                autocommit=False,
                autoflush=False,
                bind=self.engine,
            )
            self._initialized = True

    def create_tables(self) -> None:
        Base.metadata.create_all(bind=self.engine)

    def get_session(self) -> Session:
        return self.session_factory()


database = Database(settings.database_url)
engine = database.engine
SessionLocal = database.session_factory


def get_db() -> Generator[Session, None, None]:
    db = database.get_session()
    try:
        yield db
    finally:
        db.close()
