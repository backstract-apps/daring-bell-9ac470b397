from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class DesignAttempts(Base):
    __tablename__ = "design_attempts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    system_design_id = Column(Integer)
    notes = Column(String, nullable=True)
    reviewed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class MockInterviewSessions(Base):
    __tablename__ = "mock_interview_sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    session_type = Column(String, nullable=True)
    problem_id = Column(Integer, nullable=True)
    system_design_id = Column(Integer, nullable=True)
    duration_seconds = Column(Integer, nullable=True)
    hints_used_count = Column(Integer, nullable=True)
    feedback = Column(String, nullable=True)
    started_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    completed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ProblemAttempts(Base):
    __tablename__ = "problem_attempts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    problem_id = Column(Integer)
    status = Column(String, nullable=True)
    code_submitted = Column(String, nullable=True)
    language = Column(String, nullable=True)
    time_taken_seconds = Column(Integer, nullable=True)
    hint_used = Column(Integer, nullable=True)
    notes = Column(String, nullable=True)
    next_review_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    attempted_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Problems(Base):
    __tablename__ = "problems"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String)
    description = Column(String)
    difficulty = Column(String)
    topics = Column(String, nullable=True)
    companies = Column(String, nullable=True)
    constraints = Column(String, nullable=True)
    examples = Column(String, nullable=True)
    solution_code = Column(String, nullable=True)
    hints = Column(String, nullable=True)
    is_active = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class StudyPlanTasks(Base):
    __tablename__ = "study_plan_tasks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    study_plan_id = Column(Integer)
    problem_id = Column(Integer, nullable=True)
    system_design_id = Column(Integer, nullable=True)
    scheduled_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    is_completed = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class StudyPlans(Base):
    __tablename__ = "study_plans"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    plan_name = Column(String)
    start_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    target_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    daily_problem_quota = Column(Integer, nullable=True)
    focus_topics = Column(String, nullable=True)
    is_active = Column(Integer, nullable=True)
    progress_percentage = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SystemDesigns(Base):
    __tablename__ = "system_designs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String)
    category = Column(String, nullable=True)
    description = Column(String, nullable=True)
    content = Column(String, nullable=True)
    difficulty = Column(String, nullable=True)
    tags = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserBookmarks(Base):
    __tablename__ = "user_bookmarks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    problem_id = Column(Integer, nullable=True)
    system_design_id = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserProfiles(Base):
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    display_name = Column(String, nullable=True)
    target_company = Column(String, nullable=True)
    target_role = Column(String, nullable=True)
    interview_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    streak_count = Column(Integer, nullable=True)
    readiness_score = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


