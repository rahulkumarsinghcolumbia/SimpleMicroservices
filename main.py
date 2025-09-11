from __future__ import annotations

import os
import socket
from datetime import datetime
from typing import Dict, List
from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi import Query, Path
from starlette.responses import JSONResponse

from models.course import CourseRead, CourseCreate, CourseUpdate
from models.health import Health
from models.student import StudentRead, StudentCreate, StudentUpdate

port = int(os.environ.get("FASTAPIPORT", 8000))

# -----------------------------------------------------------------------------
# Fake in-memory "databases"
# -----------------------------------------------------------------------------
students: Dict[str, StudentRead] = {}
courses: Dict[str, CourseRead] = {}

app = FastAPI(
    title="Student and Course API",
    description="Demo FastAPI app using Pydantic v2 models for Student and Course API",
    version="0.1.0",
)

# -----------------------------------------------------------------------------
# Course endpoints
# -----------------------------------------------------------------------------

def make_health(echo: Optional[str], path_echo: Optional[str]=None) -> Health:
    return Health(
        status=200,
        status_message="OK",
        timestamp=datetime.utcnow().isoformat() + "Z",
        ip_address=socket.gethostbyname(socket.gethostname()),
        echo=echo,
        path_echo=path_echo
    )

@app.get("/health", response_model=Health)
def get_health_no_path(echo: str | None = Query(None, description="Optional echo string")):
    # Works because path_echo is optional in the model
    return make_health(echo=echo, path_echo=None)

@app.get("/health/{path_echo}", response_model=Health)
def get_health_with_path(
    path_echo: str = Path(..., description="Required echo in the URL path"),
    echo: str | None = Query(None, description="Optional echo string"),
):
    return make_health(echo=echo, path_echo=path_echo)

@app.post("/courses", response_model=CourseRead, status_code=201)
def create_course(course: CourseCreate):
    if course.id in courses:
        raise HTTPException(status_code=400, detail="Course with this ID already exists")
    courses[course.id] = CourseRead(**course.model_dump())
    return courses[course.id]

@app.get("/courses", response_model=List[CourseRead])
def list_courses(
    course_name: Optional[str] = Query(None, description="Filter by Course Name"),
    class_days: Optional[str] = Query(None, description="Filter by class days"),
    enrolled_students: Optional[str] = Query(None, description="Filter by number of enrolled students"),
):
    results = list(courses.values())

    if course_name is not None:
        results = [c for c in results if course_name.lower() in c.course_name.lower()]
    if class_days is not None:
        results = [c for c in results if c.class_days.lower() == class_days.lower()]
    if enrolled_students is not None:
        results = [c for c in results if c.enrolled_students == enrolled_students]

    if not results:
        return JSONResponse(
            content={"message": "No courses found matching the filters"},
            status_code=200,
        )

    return results

@app.get("/courses/{course_id}", response_model=CourseRead)
def get_course(course_id: str):
    if course_id not in courses:
        raise HTTPException(status_code=404, detail="Course not found")
    return courses[course_id]

@app.patch("/courses/{course_id}", response_model=CourseRead)
def update_course(course_id: str, update: CourseUpdate):
    if course_id not in courses:
        raise HTTPException(status_code=404, detail="Course not found")
    stored = courses[course_id].model_dump()
    stored.update(update.model_dump(exclude_unset=True))
    courses[course_id] = CourseRead(**stored)
    return courses[course_id]

@app.delete("/courses/{course_id}", status_code=204)
def delete_course(course_id: str):
    if course_id not in courses:
        raise HTTPException(status_code=404, detail="Course not found")
    del courses[course_id]

# -----------------------------------------------------------------------------
# Student endpoints
# -----------------------------------------------------------------------------
@app.post("/students", response_model=StudentRead, status_code=201)
def create_student(student: StudentCreate):
    # Each student gets its own University ID; stored as StudentRead
    student_read = StudentRead(**student.model_dump())
    students[student_read.uni] = student_read
    return student_read

@app.get("/students", response_model=List[StudentRead])
def list_students(
    uni: Optional[str] = Query(None, description="Filter by Columbia UNI"),
    first_name: Optional[str] = Query(None, description="Filter by first name"),
    last_name: Optional[str] = Query(None, description="Filter by last name"),
    email: Optional[str] = Query(None, description="Filter by email"),
    phone: Optional[str] = Query(None, description="Filter by phone number"),
    birth_date: Optional[str] = Query(None, description="Filter by date of birth (YYYY-MM-DD)"),
    course_name: Optional[str] = Query(None, description="Filter by course name"),
    course_id: Optional[str] = Query(None, description="Filter by course Id"),
):
    results = list(students.values())

    if uni is not None:
        results = [s for s in results if s.uni == uni]
    if first_name is not None:
        results = [s for s in results if s.first_name == first_name]
    if last_name is not None:
        results = [s for s in results if s.last_name == last_name]
    if email is not None:
        results = [s for s in results if s.email == email]
    if phone is not None:
        results = [s for s in results if s.phone == phone]
    if birth_date is not None:
        results = [s for s in results if str(s.birth_date) == birth_date]

    # nested course filtering
    if course_name is not None:
        results = [s for s in results if any(cors.course_name == course_name for cors in s.courses)]
    if course_id is not None:
        results = [s for s in results if any(cors.id == course_id for cors in s.courses)]
    if not results:
        return JSONResponse(
            content={"message": "No students found matching the filters"},
            status_code=200,
        )

    return results

@app.get("/students/{student_id}", response_model=StudentRead)
def get_student(student_uni: str):
    if student_uni not in students:
        raise HTTPException(status_code=404, detail="Student not found")
    return students[student_uni]

@app.patch("/students/{student_id}", response_model=StudentRead)
def update_student(student_uni: str, update: StudentUpdate):
    if student_uni not in students:
        raise HTTPException(status_code=404, detail="Student not found")
    stored = students[student_uni].model_dump()
    stored.update(update.model_dump(exclude_unset=True))
    students[student_uni] = StudentRead(**stored)
    return students[student_uni]

@app.delete("/students/{student_id}", status_code=204)
def delete_student(student_uni: str):
    if student_uni not in students:
        raise HTTPException(status_code=404, detail="Student not found")
    del students[student_uni]

# -----------------------------------------------------------------------------
# Root
# -----------------------------------------------------------------------------
@app.get("/")
def root():
    return {"message": "Welcome to the Student/Course API. See /docs for OpenAPI UI."}

# -----------------------------------------------------------------------------
# Entrypoint for `python main.py`
# -----------------------------------------------------------------------------
if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)
