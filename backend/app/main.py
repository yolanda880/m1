from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import inspect, text
from app.core.config import settings
from app.core.database import engine, Base
from app.api.v1 import todos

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
    allow_origin_regex=r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(todos.router, prefix="/api/v1")


@app.get("/")
def root():
    """Root endpoint"""
    return {"message": "Todo API is running"}


@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}
