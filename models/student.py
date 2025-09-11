from __future__ import annotations

from typing import Optional, List, Annotated
from uuid import UUID, uuid4
from datetime import date, datetime
from pydantic import BaseModel, Field, EmailStr, StringConstraints

from .course import CourseBase

# Columbia UNI: 2–3 lowercase letters + 1–4 digits (e.g., abc1234)
UNIType = Annotated[str, StringConstraints(pattern=r"^[a-z]{2,3}\d{1,4}$")]

class StudentBase(BaseModel):
    uni: UNIType = Field(
        ...,
        description="Columbia University UNI (2–3 lowercase letters + 1–4 digits).",
        json_schema_extra={"example": "rs4777 Or abc1234"},
    )
    first_name: str = Field(
        ...,
        description="Given name.",
        json_schema_extra={"example": "Rahul"},
    )
    last_name: str = Field(
        ...,
        description="Family name.",
        json_schema_extra={"example": "Singh"},
    )
    email: EmailStr = Field(
        ...,
        description="Primary email address.",
        json_schema_extra={"example": "rs4777@columbia.edu"},
    )
    phone: Optional[str] = Field(
        None,
        description="Contact phone number in any reasonable format.",
        json_schema_extra={"example": "+1-646-895-5796"},
    )
    birth_date: Optional[date] = Field(
        None,
        description="Date of birth (YYYY-MM-DD).",
        json_schema_extra={"example": "2000-07-15"},
    )

    # Embed courses (each with persistent ID)
    courses: List[CourseBase] = Field(
        default_factory=list,
        description="Courses linked to this student (each carries a persistent Course ID).",
        json_schema_extra={
            "example": [
                {
                    "id": "COMS 4153",
                    "course_name": "Cloud Computing",
                    "class_days": "Friday",
                    "enrolled_students": None,
                }
            ]
        },
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "uni": "rs4777",
                    "first_name": "Rahul",
                    "last_name": "Singh",
                    "email": "rs4777@columbia.edu",
                    "phone": "+1-646-895-5796",
                    "birth_date": "2000-07-15",
                    "courses": [
                        {
                            "id": "COMS 4153",
                            "course_name": "Cloud Computing",
                            "class_days": "Friday",
                            "enrolled_students": "200",
                        }
                    ],
                }
            ]
        }
    }

class StudentCreate(StudentBase):
    """Creation payload for a Student."""
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "uni": "rs4777",
                    "first_name": "Rahul",
                    "last_name": "Singh",
                    "email": "rs4777@columbia.edu",
                    "phone": "+1-646-895-5796",
                    "birth_date": "2000-07-15",
                    "courses": [
                        {
                            "id": "COMS4153",
                            "course_name": "Cloud Computing",
                            "class_days": "Friday",
                            "enrolled_students": "200",
                        }
                    ],
                }
            ]
        }
    }

class StudentUpdate(BaseModel):
    """Partial update for a Student; supply only fields to change."""
    uni: Optional[UNIType] = Field(
        None, description="Columbia UNI.", json_schema_extra={"example": "rs4777"}
    )
    first_name: Optional[str] = Field(None, json_schema_extra={"example": "Rahul"})
    last_name: Optional[str] = Field(None, json_schema_extra={"example": "Singh"})
    email: Optional[EmailStr] = Field(None, json_schema_extra={"example": "rs4777@columbia.edu"})
    phone: Optional[str] = Field(None, json_schema_extra={"example": "+1 646 895 5796"})
    birth_date: Optional[date] = Field(None, json_schema_extra={"example": "2000-07-15"})
    courses: Optional[List[CourseBase]] = Field(
        None,
        description="Replace the entire set of courses with this list.",
        json_schema_extra={
            "example": [
                {
                    "id": "COMS4153",
                    "course_name": "Cloud Computing",
                    "class_days": "Friday",
                    "enrolled_students": "200",
                }
            ]
        },
    )

    model_config = {
        "json_schema_extra": {
            "example": {
                "uni": "rs4777",
                "first_name": "Rahul",
                "last_name": "Singh",
                "email": "rs4777@columbia.edu",
                "phone": "+1-646-895-5796",
                "birth_date": "2000-07-15",
                "courses": [
                    {
                        "id": "COMS4111",
                        "course_name": "Intro to DB",
                        "class_days": "Monday",
                        "enrolled_students": "200",
                    }
                ]
            }
        }
    }


class StudentRead(StudentBase):
    """Server representation returned to clients."""
    id: UUID = Field(
        default_factory=uuid4,
        description="University-generated Student ID.",
        json_schema_extra={"example": "99999999-9999-4999-8999-999999999999"},
    )
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="Creation timestamp (UTC).",
        json_schema_extra={"example": "2025-09-05T10:20:30Z"},
    )
    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="Last update timestamp (UTC).",
        json_schema_extra={"example": "2025-09-05T12:00:00Z"},
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "uni": "rs4777",
                    "first_name": "Rahul",
                    "last_name": "Singh",
                    "email": "rs4777@columbia.edu",
                    "phone": "+1-646-895-5796",
                    "birth_date": "2000-07-15",
                    "courses": [
                        {
                            "id": "COMS 4111",
                            "course_name": "Intro to DB",
                            "class_days": "Monday",
                            "enrolled_students": "200",
                        },
                        {
                            "id": "COMS 4153",
                            "course_name": "Cloud Computing",
                            "class_days": "Friday",
                            "enrolled_students": "200",
                        }
                    ],
                    "created_at": "2025-09-05T10:20:30Z",
                    "updated_at": "2025-09-05T12:00:00Z",
                }
            ]
        }
    }
