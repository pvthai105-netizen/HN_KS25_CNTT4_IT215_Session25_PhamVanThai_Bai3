import os

from datetime import datetime

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    UploadFile,
    status,
)

from sqlalchemy.orm import Session

from database import get_db
from models import Submission
from schemas import (
    SubmissionData,
    SubmissionResponse,
)

from services import (
    validate_student,
    validate_assignment,
    get_next_attempt,
    validate_file,
    generate_stored_filename,
    save_file,
)


router = APIRouter(
    prefix="/api/v1/submissions",
    tags=["Submissions"],
)


STORAGE_DIR = ("storage/submissions")


@router.post(
    "",
    response_model=SubmissionResponse
)
async def submit_assignment(
    student_id: str = Form(...),
    student_name: str = Form(...),
    assignment_id: int = Form(...),
    note: str | None = Form(None),
    submission_file: UploadFile = File(...),
    db: Session = Depends(get_db),
):

    valid_student, student_data = validate_student(
        student_id,
        student_name
    )

    if not valid_student:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=student_data
        )

    student_id = student_data["student_id"]
    student_name = student_data["student_name"]


    valid_assignment, assignment, error = (
        validate_assignment(assignment_id)
    )

    if assignment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=error
        )

    if not valid_assignment:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=error
        )
    attempt = get_next_attempt(
        db,
        student_id,
        assignment_id
    )

    if attempt is None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Maximum 3 submission attempts allowed"
        )


    valid_file, file_data = await validate_file(
        submission_file,
        assignment["allowed_extensions"],
        assignment["max_size_mb"]
    )

    if not valid_file:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=file_data
        )

    original_filename = file_data[
        "original_filename"
    ]

    file_ext = file_data[
        "file_ext"
    ]

    file_size = file_data[
        "file_size"
    ]


    stored_filename = generate_stored_filename(
        student_id,
        assignment_id,
        attempt,
        file_ext
    )


    student_storage_dir = os.path.join(
        STORAGE_DIR,
        f"assignment_{assignment_id}",
        student_id
    )

    os.makedirs(
        student_storage_dir,
        exist_ok=True
    )

    file_path = os.path.join(
        student_storage_dir,
        stored_filename
    )



    file_saved = await save_file(
        submission_file,
        file_path
    )

    if not file_saved:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to save submission file"
        )



    submitted_at = datetime.now()

    submission = Submission(
        student_id=student_id,
        student_name=student_name,
        assignment_id=assignment_id,
        note=note.strip() if note else None,
        attempt=attempt,
        original_filename=original_filename,
        stored_filename=stored_filename,
        file_size=file_size,
        submitted_at=submitted_at
    )

    try:
        db.add(submission)
        db.commit()
        db.refresh(submission)

    except Exception:
        db.rollback()

        if os.path.exists(file_path):
            os.remove(file_path)

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to record submission"
        )

    return {
        "success": True,
        "message": "Submission uploaded successfully",
        "data": {
            "student_id": submission.student_id,
            "assignment_id": submission.assignment_id,
            "attempt": submission.attempt,
            "original_filename": submission.original_filename,
            "stored_filename": submission.stored_filename,
            "file_size": submission.file_size,
            "submitted_at": submission.submitted_at,
        }
    }
