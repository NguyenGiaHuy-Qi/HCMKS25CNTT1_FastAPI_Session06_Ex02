from fastapi import FastAPI, HTTPException, Query, status
from pydantic import BaseModel, Field

app = FastAPI()

courses = [
    {"id": 1, "code": "PY101", "name": "Python Basic", "duration": 30, "fee": 3000000},
    {"id": 2, "code": "API101", "name": "FastAPI Basic", "duration": 24, "fee": 2500000},
    {"id": 3, "code": "JV101", "name": "Java Basic", "duration": 40, "fee": 4000000}
]


class Course(BaseModel):
    code: str
    name: str = Field(..., min_length=1)
    duration: int = Field(..., gt=0)
    fee: float = Field(..., ge=0)


# ===========================
# Thêm khóa học
# ===========================
@app.post("/courses", status_code=status.HTTP_201_CREATED)
def create_course(course: Course):

    for item in courses:
        if item["code"] == course.code:
            raise HTTPException(
                status_code=400,
                detail="Course code already exists"
            )

    new_course = {
        "id": len(courses) + 1,
        "code": course.code,
        "name": course.name,
        "duration": course.duration,
        "fee": course.fee
    }

    courses.append(new_course)

    return {
        "message": "Create course successfully",
        "data": new_course
    }


# ===========================
# Danh sách khóa học + tìm kiếm
# ===========================
@app.get("/courses")
def get_courses(
    keyword: str = Query(None),
    min_fee: float = Query(None),
    max_fee: float = Query(None)
):

    result = []

    for course in courses:

        if keyword:
            if keyword.lower() not in course["name"].lower() and keyword.lower() not in course["code"].lower():
                continue

        if min_fee is not None:
            if course["fee"] < min_fee:
                continue

        if max_fee is not None:
            if course["fee"] > max_fee:
                continue

        result.append(course)

    return result


# ===========================
# Chi tiết khóa học
# ===========================
@app.get("/courses/{course_id}")
def get_course(course_id: int):

    for course in courses:
        if course["id"] == course_id:
            return course

    raise HTTPException(
        status_code=404,
        detail="Course not found"
    )


# ===========================
# Cập nhật khóa học
# ===========================
@app.put("/courses/{course_id}")
def update_course(course_id: int, course: Course):

    course_found = None

    for item in courses:
        if item["id"] == course_id:
            course_found = item
            break

    if course_found is None:
        raise HTTPException(
            status_code=404,
            detail="Course not found"
        )

    for item in courses:
        if item["code"] == course.code and item["id"] != course_id:
            raise HTTPException(
                status_code=400,
                detail="Course code already exists"
            )

    course_found["code"] = course.code
    course_found["name"] = course.name
    course_found["duration"] = course.duration
    course_found["fee"] = course.fee

    return {
        "message": "Update course successfully",
        "data": course_found
    }


# ===========================
# Xóa khóa học
# ===========================
@app.delete("/courses/{course_id}")
def delete_course(course_id: int):

    for course in courses:
        if course["id"] == course_id:
            courses.remove(course)
            return {
                "message": "Delete course successfully"
            }

    raise HTTPException(
        status_code=404,
        detail="Course not found"
    )