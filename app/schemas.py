from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


class StudentCreate(BaseModel):
    name: str = Field(min_length=1)
    email: str = Field(min_length=1)
    major: Optional[str] = None
    gpa: Optional[float] = Field(default=None, ge=0.0, le=4.0)


class StudentUpdate(BaseModel):
    """PUT: full replacement. Omitted major/gpa are reset to null."""

    name: str = Field(min_length=1)
    email: str = Field(min_length=1)
    major: Optional[str] = None
    gpa: Optional[float] = Field(default=None, ge=0.0, le=4.0)


class StudentPatch(BaseModel):
    """PATCH: every field is optional; only the fields sent are changed."""

    name: Optional[str] = Field(default=None, min_length=1)
    email: Optional[str] = Field(default=None, min_length=1)
    major: Optional[str] = None
    gpa: Optional[float] = Field(default=None, ge=0.0, le=4.0)

    # Runs only when the field is sent: it may be omitted, but not set to null,
    # because these columns are required in the database.
    @field_validator("name", "email")
    @classmethod
    def not_null(cls, value):
        if value is None:
            raise ValueError("cannot be null")
        return value


class StudentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    major: Optional[str] = None
    gpa: Optional[float] = None
