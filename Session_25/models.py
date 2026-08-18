from sqlalchemy import Column, Integer, String, DateTime

from database import Base


class Submission(Base):
    __tablename__ = "submissions"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(String(20), nullable=False, index=True)
    student_name = Column(String(100), nullable=False)
    assignment_id = Column(Integer, nullable=False, index=True)
    note = Column(String(500), nullable=True )
    attempt = Column(Integer, nullable=False)
    original_filename = Column(String(255), nullable=False)
    stored_filename = Column(String(255), nullable=False)
    file_size = Column(Integer, nullable=False)
    submitted_at = Column(DateTime, nullable=False)