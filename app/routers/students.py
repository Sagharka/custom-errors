from typing import List, Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.exceptions import AppValidationError, DuplicateError, NotFoundError
from app.models import Student
from app.schemas import StudentCreate, StudentPatch, StudentResponse, StudentUpdate

router = APIRouter(prefix="/students", tags=["students"])


def get_student_or_error(student_id: int, db: Session) -> Student:
    student = db.get(Student, student_id)
    if student is None:
        raise NotFoundError(f"Student {student_id} not found")
    return student


def check_name(name: Optional[str]) -> None:
    """Domain rule: "   " passes Pydantic's min_length but is not a real name."""
    if name is not None and not name.strip():
        raise AppValidationError("Name cannot be blank")


def commit_or_duplicate(db: Session, email: str) -> None:
    """Commit; the unique constraint on email becomes a DuplicateError."""
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise DuplicateError(f"Email {email} is already registered")


@router.post("", response_model=StudentResponse, status_code=status.HTTP_201_CREATED)
def create_student(payload: StudentCreate, db: Session = Depends(get_db)):
    check_name(payload.name)
    student = Student(**payload.model_dump())
    db.add(student)
    commit_or_duplicate(db, payload.email)
    db.refresh(student)
    return student


@router.get("", response_model=List[StudentResponse])
def list_students(
    major: Optional[str] = None,
    min_gpa: Optional[float] = Query(default=None, ge=0.0, le=4.0),
    db: Session = Depends(get_db),
):
    query = select(Student).order_by(Student.id)
    if major is not None:
        query = query.where(Student.major == major)
    if min_gpa is not None:
        query = query.where(Student.gpa >= min_gpa)
    return db.scalars(query).all()


@router.get("/{student_id}", response_model=StudentResponse)
def get_student(student_id: int, db: Session = Depends(get_db)):
    return get_student_or_error(student_id, db)


@router.put("/{student_id}", response_model=StudentResponse)
def replace_student(
    student_id: int, payload: StudentUpdate, db: Session = Depends(get_db)
):
    student = get_student_or_error(student_id, db)
    check_name(payload.name)
    for field, value in payload.model_dump().items():
        setattr(student, field, value)
    commit_or_duplicate(db, payload.email)
    db.refresh(student)
    return student


@router.patch("/{student_id}", response_model=StudentResponse)
def patch_student(
    student_id: int, payload: StudentPatch, db: Session = Depends(get_db)
):
    student = get_student_or_error(student_id, db)
    check_name(payload.name)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(student, field, value)
    commit_or_duplicate(db, student.email)
    db.refresh(student)
    return student


@router.delete("/{student_id}")
def delete_student(student_id: int, db: Session = Depends(get_db)):
    student = get_student_or_error(student_id, db)
    db.delete(student)
    db.commit()
    return {"message": f"Student {student_id} deleted successfully"}
