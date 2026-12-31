from datetime import datetime
from sqlalchemy import JSON, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

engine = create_engine("sqlite:///testpilot.db")
Session = sessionmaker(engine)


class Base(DeclarativeBase):
    pass


class TestRun(Base):
    __tablename__ = "test_runs"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int]
    website: Mapped[str]
    total: Mapped[int]
    passed: Mapped[int]
    failed: Mapped[int]
    results: Mapped[list] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(default=datetime.now)

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(unique=True)
    password_hash: Mapped[str]
Base.metadata.create_all(engine)