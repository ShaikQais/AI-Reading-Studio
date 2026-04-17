from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    full_name: Mapped[str] = mapped_column(String(255))
    favorite_genres: Mapped[str] = mapped_column(Text, default="")  # comma-separated
    reading_goal_books_per_month: Mapped[int] = mapped_column(Integer, default=2)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    ratings = relationship("BookRating", back_populates="user")
    comprehension_attempts = relationship("ComprehensionAttempt", back_populates="user")
    taste_responses = relationship("TasteResponse", back_populates="user")
    reader_reflections = relationship("ReaderReflection", back_populates="user")


class BookRating(Base):
    __tablename__ = "book_ratings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    book_id: Mapped[str] = mapped_column(String(64), index=True)
    rating: Mapped[int] = mapped_column(Integer)  # 1-5
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="ratings")


class BookFavorite(Base):
    __tablename__ = "book_favorites"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    book_id: Mapped[str] = mapped_column(String(64), index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class ReadingEvent(Base):
    __tablename__ = "reading_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    book_id: Mapped[str] = mapped_column(String(64), index=True)
    event_type: Mapped[str] = mapped_column(String(32))  # view, search_hit
    query: Mapped[str | None] = mapped_column(String(512), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class ComprehensionAttempt(Base):
    __tablename__ = "comprehension_attempts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    book_id: Mapped[str] = mapped_column(String(64), index=True)
    overall_score: Mapped[float] = mapped_column(Float)
    per_question: Mapped[dict] = mapped_column(JSON)
    sentiment_label: Mapped[str] = mapped_column(String(32))
    sentiment_polarity: Mapped[float] = mapped_column(Float)
    feedback_summary: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="comprehension_attempts")


class TasteResponse(Base):
    """Free-text answers about reading taste—fed into TF–IDF similarity for recommendations."""

    __tablename__ = "taste_responses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    book_id: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    answers: Mapped[list] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="taste_responses")


class ReaderReflection(Base):
    """Book-specific reflective Q&A—aggregated into the same TF–IDF preference blob as taste."""

    __tablename__ = "reader_reflections"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    book_id: Mapped[str] = mapped_column(String(64), index=True)
    answers: Mapped[list] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="reader_reflections")


class ChapterTutorSession(Base):
    __tablename__ = "chapter_tutor_sessions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    book_id: Mapped[str] = mapped_column(String(64), index=True)
    chapter_index: Mapped[int] = mapped_column(Integer)
    transcript: Mapped[list] = mapped_column(JSON)
    overall_score: Mapped[float] = mapped_column(Float, default=0.0)
    sentiment_label: Mapped[str] = mapped_column(String(32), default="neutral")
    sentiment_polarity: Mapped[float] = mapped_column(Float, default=0.0)
    summary: Mapped[str] = mapped_column(Text, default="")
    is_complete: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
