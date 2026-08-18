from datetime import datetime

from pydantic import BaseModel


class SubmissionData(BaseModel):
    student_id: str
    assignment_id: int
    attempt: int
    original_filename: str
    stored_filename: str
    file_size: int
    submitted_at: datetime


class SubmissionResponse(BaseModel):
    success: bool
    message: str
    data: SubmissionData