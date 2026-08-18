import os
import re
import uuid
import shutil

from datetime import datetime

from fastapi import UploadFile

from models import Submission


def validate_student(
    student_id: str,
    student_name: str
):
    student_id = student_id.strip()
    student_name = student_name.strip()

    if not student_id:
        return False, "student_id không được để trống"

    if not re.fullmatch(
        r"SV\d{6}",
        student_id
    ):
        return False, "student_id phải có dạng SV + 6 chữ số"

    if not student_name:
        return False, "student_name không được để trống"

    return True, {
        "student_id": student_id,
        "student_name": student_name
    }

ASSIGNMENTS = {
    1: {
        "id": 1,
        "title": "FastAPI CRUD",
        "deadline": "2026-08-15T23:59:59",
        "allowed_extensions": [".zip", ".pdf"],
        "max_size_mb": 20,
        "is_open": True,
    },

    2: {
        "id": 2,
        "title": "Python Final Project",
        "deadline": "2026-07-20T23:59:59",
        "allowed_extensions": [".zip"],
        "max_size_mb": 50,
        "is_open": False,
    },
}

def validate_assignment(
    assignment_id: int
):
    assignment = ASSIGNMENTS.get(
        assignment_id
    )

    if assignment is None:
        return False, None, (
            "Assignment not found"
        )

    if not assignment["is_open"]:
        return False, None, (
            "Assignment is closed"
        )

    deadline = datetime.fromisoformat(
        assignment["deadline"]
    )

    if datetime.now() > deadline:
        return False, None, (
            "Assignment deadline has passed"
        )

    return True, assignment, None


def get_next_attempt(
    db,
    student_id: str,
    assignment_id: int
):
    submission_count = (
        db.query(Submission)
        .filter(
            Submission.student_id == student_id,
            Submission.assignment_id == assignment_id
        )
        .count()
    )

    if submission_count >= 3:
        return None

    return submission_count + 1

async def validate_file(
    file: UploadFile,
    allowed_extensions: list[str],
    max_size_mb: int
):
    if not file.filename:
        return False, "File phải có tên"

    original_filename = os.path.basename(
        file.filename
    )

    if not original_filename:
        return False, "Tên file không hợp lệ"

    file_ext = os.path.splitext(
        original_filename
    )[1].lower()

    if file_ext not in allowed_extensions:
        return False, (
            f"Chỉ cho phép file: "
            f"{', '.join(allowed_extensions)}"
        )

    max_size = max_size_mb * 1024 * 1024

    total_size = 0

    while True:
        chunk = await file.read(1024 * 1024)

        if not chunk:
            break

        total_size += len(chunk)

        if total_size > max_size:
            await file.seek(0)

            return False, (
                f"File vượt quá "
                f"{max_size_mb} MB"
            )

    if total_size == 0:
        await file.seek(0)

        return False, "File không được rỗng"

    await file.seek(0)

    return True, {
        "original_filename": original_filename,
        "file_ext": file_ext,
        "file_size": total_size
    }

def generate_stored_filename(
    student_id: str,
    assignment_id: int,
    attempt: int,
    file_ext: str
):
    unique_string = uuid.uuid4().hex[:4]

    return (
        f"{student_id}_"
        f"assignment_{assignment_id}_"
        f"attempt_{attempt}_"
        f"{unique_string}"
        f"{file_ext}"
    )

async def save_file(
    file: UploadFile,
    file_path: str
):
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(
                file.file,
                buffer
            )

        return True

    except Exception:
        if os.path.exists(file_path):
            os.remove(file_path)

        return False