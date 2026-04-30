from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import inspect, text
from app.core.config import settings
from app.core.database import engine, Base
from app.api.v1 import auth, todos, focus, ai
from app.models import todo as todo_models  # noqa: F401
from app.models import user as user_models  # noqa: F401

# Create database tables
Base.metadata.create_all(bind=engine)


def _ensure_subtask_datetime_columns():
    """Lightweight schema patch for existing sqlite subtasks table."""
    if "sqlite" not in settings.DATABASE_URL:
        return

    inspector = inspect(engine)
    if "subtasks" not in inspector.get_table_names():
        return

    existing_columns = {column["name"] for column in inspector.get_columns("subtasks")}
    alter_statements = []
    if "due_date" not in existing_columns:
        alter_statements.append("ALTER TABLE subtasks ADD COLUMN due_date DATETIME")
    if "end_time" not in existing_columns:
        alter_statements.append("ALTER TABLE subtasks ADD COLUMN end_time DATETIME")

    if not alter_statements:
        return

    with engine.begin() as conn:
        for statement in alter_statements:
            conn.execute(text(statement))


_ensure_subtask_datetime_columns()


def _ensure_user_columns():
    """Patch existing sqlite tables with user ownership columns."""
    if "sqlite" not in settings.DATABASE_URL:
        return

    inspector = inspect(engine)
    table_names = set(inspector.get_table_names())

    if "users" in table_names:
        user_columns = {column["name"] for column in inspector.get_columns("users")}
        if "avatar_url" not in user_columns:
            with engine.begin() as conn:
                conn.execute(text("ALTER TABLE users ADD COLUMN avatar_url VARCHAR(2000)"))

    if "todos" in table_names:
        todo_columns = {column["name"] for column in inspector.get_columns("todos")}
        if "user_id" not in todo_columns:
            with engine.begin() as conn:
                conn.execute(text("ALTER TABLE todos ADD COLUMN user_id VARCHAR(50)"))

    if "focus_sessions" in table_names:
        focus_columns = {column["name"] for column in inspector.get_columns("focus_sessions")}
        if "user_id" not in focus_columns:
            with engine.begin() as conn:
                conn.execute(text("ALTER TABLE focus_sessions ADD COLUMN user_id VARCHAR(50)"))

    with engine.begin() as conn:
        legacy_id = "legacy-user"
        conn.execute(
            text(
                "INSERT OR IGNORE INTO users (id, email, username, hashed_password, created_at) "
                "VALUES (:id, :email, :username, :password, CURRENT_TIMESTAMP)"
            ),
            {
                "id": legacy_id,
                "email": "legacy@example.com",
                "username": "legacy",
                "password": "disabled_legacy_account"
            }
        )
        conn.execute(
            text("UPDATE todos SET user_id = :legacy_id WHERE user_id IS NULL OR user_id = ''"),
            {"legacy_id": legacy_id},
        )
        conn.execute(
            text("UPDATE focus_sessions SET user_id = :legacy_id WHERE user_id IS NULL OR user_id = ''"),
            {"legacy_id": legacy_id},
        )


_ensure_user_columns()


def _ensure_focus_columns():
    """Lightweight schema patch for existing sqlite tables."""
    if "sqlite" not in settings.DATABASE_URL:
        return

    inspector = inspect(engine)
    table_names = set(inspector.get_table_names())

    with engine.begin() as conn:
        if "todos" in table_names:
            todo_cols = {column["name"] for column in inspector.get_columns("todos")}
            if "focus_seconds" not in todo_cols:
                conn.execute(text("ALTER TABLE todos ADD COLUMN focus_seconds INTEGER DEFAULT 0"))

        if "subtasks" in table_names:
            subtask_cols = {column["name"] for column in inspector.get_columns("subtasks")}
            if "focus_seconds" not in subtask_cols:
                conn.execute(text("ALTER TABLE subtasks ADD COLUMN focus_seconds INTEGER DEFAULT 0"))

        if "focus_sessions" in table_names:
            focus_cols = {column["name"] for column in inspector.get_columns("focus_sessions")}
            if "todo_id" not in focus_cols:
                conn.execute(text("ALTER TABLE focus_sessions ADD COLUMN todo_id VARCHAR(50)"))
            if "subtask_id" not in focus_cols:
                conn.execute(text("ALTER TABLE focus_sessions ADD COLUMN subtask_id VARCHAR(50)"))


_ensure_focus_columns()

# Create FastAPI app
app = FastAPI(
    title="Todo API",
    description="Vue + Python TodoList API",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_origin_regex=settings.CORS_ORIGIN_REGEX or None,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(todos.router, prefix="/api/v1")
app.include_router(focus.router, prefix="/api/v1")
app.include_router(auth.router, prefix="/api/v1")
app.include_router(ai.router, prefix="/api/v1")


@app.get("/")
def root():
    """Root endpoint"""
    return {"message": "Todo API is running"}


@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}
