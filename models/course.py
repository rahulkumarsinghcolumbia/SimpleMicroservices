from __future__ import annotations

from datetime import datetime
from typing import Optional, Annotated
from pydantic import BaseModel, Field, StringConstraints

CourseIDType = Annotated[str, StringConstraints(pattern=r"^[A-Z]{2,4}\d{3,4}$")]


class CourseBase(BaseModel):
    id: CourseIDType = Field(
        ...,
        description="Persistent Course ID (University-generated).",
        json_schema_extra={"example": "COMS4153"},
    )
    course_name: str = Field(
        ...,
        description="Course Name.",
        json_schema_extra={"example": "Cloud Computing"},
    )
    class_days: str = Field(
        ...,
        description="Days class will be conducted.",
        json_schema_extra={"example": "Fridays"},
    )
    enrolled_students: Optional[str] = Field(
        None,
        description="Total enrolled students.",
        json_schema_extra={"example": "200"},
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "id": "COMS4153",
                    "course_name": "Cloud Computing",
                    "class_days": "Friday",
                    "enrolled_students": "200",
                }
            ]
        }
    }

class CourseCreate(CourseBase):
    """Creation payload; ID is generated University-side but present in the base model."""
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "id": "COMS4153",
                    "course_name": "Cloud Computing",
                    "class_days": "Friday",
                    "enrolled_students": "200",
                }
            ]
        }
    }

class CourseUpdate(BaseModel):
    """Partial update; Course ID is taken from the path, not the body."""
    course_name: Optional[str] = Field(
        None, description="Course Name.", json_schema_extra={"example": "Cloud Computing"}
    )
    class_days: Optional[str] = Field(
        None, description="When is the class scheduled", json_schema_extra={"example": "Mondays"}
    )
    enrolled_students: Optional[str] = Field(
        None, description="Total enrolled students in the class", json_schema_extra={"example": "200"}
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "id": "COMS4111",
                    "course_name": "Intro to DB",
                    "class_days": "Monday",
                    "enrolled_students": "200",
                },
            ]
        }
    }

class CourseRead(CourseBase):
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="Creation timestamp (UTC).",
        json_schema_extra={"example": "2025-09-05T10:20:30Z"},
    )
    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="Last update timestamp (UTC).",
        json_schema_extra={"example": "2025-09-06T12:00:00Z"},
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "id": "COMS4111",
                    "course_name": "Intro to DB",
                    "class_days": "Monday",
                    "enrolled_students": "200",
                    "created_at": "2025-09-05T10:20:30Z",
                    "updated_at": "2025-09-06T12:00:00Z",
                }
            ]
        }
    }

