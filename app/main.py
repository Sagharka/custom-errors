from fastapi import FastAPI

from app import models  # noqa: F401  (registers the Student table on Base)
from app.database import Base, engine
from app.exceptions import (
    AppValidationError,
    DuplicateError,
    NotFoundError,
    app_validation_handler,
    duplicate_handler,
    not_found_handler,
)
from app.routers import students

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Error-Resilient Student API")

app.add_exception_handler(NotFoundError, not_found_handler)
app.add_exception_handler(DuplicateError, duplicate_handler)
app.add_exception_handler(AppValidationError, app_validation_handler)

app.include_router(students.router)
