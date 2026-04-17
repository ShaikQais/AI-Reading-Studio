from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class LoginIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1)


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)
    full_name: str
    favorite_genres: str = ""  # e.g. "Fiction,Science"
    reading_goal_books_per_month: int = Field(default=2, ge=1, le=50)


class UserOut(BaseModel):
    id: int
    email: EmailStr
    full_name: str
    favorite_genres: str
    reading_goal_books_per_month: int
    created_at: datetime

    model_config = {"from_attributes": True}


class UserUpdate(BaseModel):
    full_name: str | None = None
    favorite_genres: str | None = None
    reading_goal_books_per_month: int | None = Field(default=None, ge=1, le=50)


class BookFacetsOut(BaseModel):
    genres: list[str] = Field(default_factory=list)
    content_modes: list[str] = Field(default_factory=list)


class BookOut(BaseModel):
    id: str
    title: str
    author: str
    genre: str
    year: int | None = None
    description: str
    avg_rating_hint: float | None = None
    content_mode: str = "legacy"
    cover_image_url: str | None = None


class QuizQuestionPublic(BaseModel):
    question: str


class ChapterSummary(BaseModel):
    index: int
    title: str
    word_count: int


class BookDetailOut(BookOut):
    content_mode: str = "legacy"
    chapters: list[ChapterSummary] = Field(default_factory=list)
    comprehension_passage: str = ""
    questions: list[QuizQuestionPublic] = Field(default_factory=list)
    reading_note: str | None = None
    external_read_url: str | None = None
    external_link_label: str | None = None


class ChapterTextOut(BaseModel):
    index: int
    title: str
    text: str


class ChapterTutorStartOut(BaseModel):
    session_id: str
    opening: str
    closing: str
    turns: list[dict]
    total_steps: int


class ChapterTutorReplyIn(BaseModel):
    step_index: int = Field(ge=0)
    message: str = Field(min_length=1, max_length=8000)


class ChapterTutorReplyOut(BaseModel):
    accepted: bool
    similarity: float
    tutor_messages: list[dict]
    step_index: int
    chapter_complete: bool
    next_prompt: str | None = None


class RatingIn(BaseModel):
    rating: int = Field(ge=1, le=5)


class ReadingEventIn(BaseModel):
    event_type: str = Field(pattern="^(view|search_hit)$")
    query: str | None = None


class ComprehensionSubmit(BaseModel):
    answers: list[str] = Field(min_length=1)


class ComprehensionQuestionResult(BaseModel):
    question: str
    your_answer: str
    semantic_similarity: float
    score_percent: float
    level: str


class ComprehensionResultOut(BaseModel):
    overall_score: float
    per_question: list[ComprehensionQuestionResult]
    sentiment_label: str
    sentiment_polarity: float
    feedback_summary: str


class ProgressItem(BaseModel):
    kind: str = "quiz"  # quiz | chapter_chat
    book_id: str
    book_title: str
    overall_score: float
    created_at: datetime
    sentiment_label: str
    chapter_index: int | None = None
    detail: str | None = None


class RecommendationOut(BaseModel):
    book: BookOut
    hybrid_score: float
    content_score: float
    collaborative_score: float


class TasteQuestionOut(BaseModel):
    id: str
    prompt: str
    placeholder: str = ""


class TasteAnswerIn(BaseModel):
    question_id: str = Field(min_length=1, max_length=64)
    text: str = Field(min_length=2, max_length=4000)


class TasteSubmitIn(BaseModel):
    """Optional book context after a quiz; answers power recommendation similarity."""
    book_id: str | None = Field(default=None, max_length=64)
    answers: list[TasteAnswerIn] = Field(min_length=1)


class TasteSubmitOut(BaseModel):
    ok: bool = True
    saved_answers: int


class BookReflectionSubmitIn(BaseModel):
    answers: list[TasteAnswerIn] = Field(min_length=1)
