from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class DesignAttempts(BaseModel):
    user_id: int
    system_design_id: int
    notes: Optional[str]=None
    reviewed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadDesignAttempts(BaseModel):
    user_id: int
    system_design_id: int
    notes: Optional[str]=None
    reviewed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class MockInterviewSessions(BaseModel):
    user_id: int
    session_type: Optional[str]=None
    problem_id: Optional[Union[int, float]]=None
    system_design_id: Optional[Union[int, float]]=None
    duration_seconds: Optional[Union[int, float]]=None
    hints_used_count: Optional[Union[int, float]]=None
    feedback: Optional[str]=None
    started_at_dt: Optional[Any]=None
    completed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadMockInterviewSessions(BaseModel):
    user_id: int
    session_type: Optional[str]=None
    problem_id: Optional[Union[int, float]]=None
    system_design_id: Optional[Union[int, float]]=None
    duration_seconds: Optional[Union[int, float]]=None
    hints_used_count: Optional[Union[int, float]]=None
    feedback: Optional[str]=None
    started_at_dt: Optional[Any]=None
    completed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ProblemAttempts(BaseModel):
    user_id: int
    problem_id: int
    status: Optional[str]=None
    code_submitted: Optional[str]=None
    language: Optional[str]=None
    time_taken_seconds: Optional[Union[int, float]]=None
    hint_used: Optional[Union[int, float]]=None
    notes: Optional[str]=None
    next_review_date_dt: Optional[Any]=None
    attempted_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadProblemAttempts(BaseModel):
    user_id: int
    problem_id: int
    status: Optional[str]=None
    code_submitted: Optional[str]=None
    language: Optional[str]=None
    time_taken_seconds: Optional[Union[int, float]]=None
    hint_used: Optional[Union[int, float]]=None
    notes: Optional[str]=None
    next_review_date_dt: Optional[Any]=None
    attempted_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Problems(BaseModel):
    title: str
    description: str
    difficulty: str
    topics: Optional[str]=None
    companies: Optional[str]=None
    constraints: Optional[str]=None
    examples: Optional[str]=None
    solution_code: Optional[str]=None
    hints: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadProblems(BaseModel):
    title: str
    description: str
    difficulty: str
    topics: Optional[str]=None
    companies: Optional[str]=None
    constraints: Optional[str]=None
    examples: Optional[str]=None
    solution_code: Optional[str]=None
    hints: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StudyPlanTasks(BaseModel):
    study_plan_id: int
    problem_id: Optional[Union[int, float]]=None
    system_design_id: Optional[Union[int, float]]=None
    scheduled_date_dt: Optional[Any]=None
    is_completed: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadStudyPlanTasks(BaseModel):
    study_plan_id: int
    problem_id: Optional[Union[int, float]]=None
    system_design_id: Optional[Union[int, float]]=None
    scheduled_date_dt: Optional[Any]=None
    is_completed: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StudyPlans(BaseModel):
    user_id: int
    plan_name: str
    start_date_dt: Optional[Any]=None
    target_date_dt: Optional[Any]=None
    daily_problem_quota: Optional[Union[int, float]]=None
    focus_topics: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    progress_percentage: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadStudyPlans(BaseModel):
    user_id: int
    plan_name: str
    start_date_dt: Optional[Any]=None
    target_date_dt: Optional[Any]=None
    daily_problem_quota: Optional[Union[int, float]]=None
    focus_topics: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    progress_percentage: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SystemDesigns(BaseModel):
    title: str
    category: Optional[str]=None
    description: Optional[str]=None
    content: Optional[str]=None
    difficulty: Optional[str]=None
    tags: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadSystemDesigns(BaseModel):
    title: str
    category: Optional[str]=None
    description: Optional[str]=None
    content: Optional[str]=None
    difficulty: Optional[str]=None
    tags: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserBookmarks(BaseModel):
    user_id: int
    problem_id: Optional[Union[int, float]]=None
    system_design_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadUserBookmarks(BaseModel):
    user_id: int
    problem_id: Optional[Union[int, float]]=None
    system_design_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProfiles(BaseModel):
    user_id: int
    display_name: Optional[str]=None
    target_company: Optional[str]=None
    target_role: Optional[str]=None
    interview_date_dt: Optional[Any]=None
    streak_count: Optional[Union[int, float]]=None
    readiness_score: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUserProfiles(BaseModel):
    user_id: int
    display_name: Optional[str]=None
    target_company: Optional[str]=None
    target_role: Optional[str]=None
    interview_date_dt: Optional[Any]=None
    streak_count: Optional[Union[int, float]]=None
    readiness_score: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PutUserProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    display_name: Optional[str]=None
    target_company: Optional[str]=None
    target_role: Optional[str]=None
    interview_date_dt: Optional[str]=None
    streak_count: Optional[Union[int, float]]=None
    readiness_score: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDesignAttempts(BaseModel):
    user_id: Union[int, float] = Field(...)
    system_design_id: Union[int, float] = Field(...)
    notes: Optional[str]=None
    reviewed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDesignAttemptsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    system_design_id: Union[int, float] = Field(...)
    notes: Optional[str]=None
    reviewed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostUserProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    display_name: Optional[str]=None
    target_company: Optional[str]=None
    target_role: Optional[str]=None
    interview_date_dt: Optional[str]=None
    streak_count: Optional[Union[int, float]]=None
    readiness_score: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserBookmarks(BaseModel):
    user_id: Union[int, float] = Field(...)
    problem_id: Optional[Union[int, float]]=None
    system_design_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserBookmarksId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    problem_id: Optional[Union[int, float]]=None
    system_design_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMockInterviewSessions(BaseModel):
    user_id: Union[int, float] = Field(...)
    session_type: Optional[str]=None
    problem_id: Optional[Union[int, float]]=None
    system_design_id: Optional[Union[int, float]]=None
    duration_seconds: Optional[Union[int, float]]=None
    hints_used_count: Optional[Union[int, float]]=None
    feedback: Optional[str]=None
    started_at_dt: Optional[str]=None
    completed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMockInterviewSessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    session_type: Optional[str]=None
    problem_id: Optional[Union[int, float]]=None
    system_design_id: Optional[Union[int, float]]=None
    duration_seconds: Optional[Union[int, float]]=None
    hints_used_count: Optional[Union[int, float]]=None
    feedback: Optional[str]=None
    started_at_dt: Optional[str]=None
    completed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSystemDesigns(BaseModel):
    title: str = Field(..., max_length=255)
    category: Optional[str]=None
    description: Optional[str]=None
    content: Optional[str]=None
    difficulty: Optional[str]=None
    tags: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSystemDesignsId(BaseModel):
    id: str = Field(..., max_length=100)
    title: str = Field(..., max_length=255)
    category: Optional[str]=None
    description: Optional[str]=None
    content: Optional[str]=None
    difficulty: Optional[str]=None
    tags: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStudyPlanTasks(BaseModel):
    study_plan_id: Union[int, float] = Field(...)
    problem_id: Optional[Union[int, float]]=None
    system_design_id: Optional[Union[int, float]]=None
    scheduled_date_dt: Optional[str]=None
    is_completed: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStudyPlanTasksId(BaseModel):
    id: str = Field(..., max_length=100)
    study_plan_id: Union[int, float] = Field(...)
    problem_id: Optional[Union[int, float]]=None
    system_design_id: Optional[Union[int, float]]=None
    scheduled_date_dt: Optional[str]=None
    is_completed: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProblemAttempts(BaseModel):
    user_id: Union[int, float] = Field(...)
    problem_id: Union[int, float] = Field(...)
    status: Optional[str]=None
    code_submitted: Optional[str]=None
    language: Optional[str]=None
    time_taken_seconds: Optional[Union[int, float]]=None
    hint_used: Optional[Union[int, float]]=None
    notes: Optional[str]=None
    next_review_date_dt: Optional[str]=None
    attempted_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProblemAttemptsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    problem_id: Union[int, float] = Field(...)
    status: Optional[str]=None
    code_submitted: Optional[str]=None
    language: Optional[str]=None
    time_taken_seconds: Optional[Union[int, float]]=None
    hint_used: Optional[Union[int, float]]=None
    notes: Optional[str]=None
    next_review_date_dt: Optional[str]=None
    attempted_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProblems(BaseModel):
    title: str = Field(..., max_length=255)
    description: str = Field(..., max_length=100)
    difficulty: str = Field(..., max_length=50)
    topics: Optional[str]=None
    companies: Optional[str]=None
    constraints: Optional[str]=None
    examples: Optional[str]=None
    solution_code: Optional[str]=None
    hints: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProblemsId(BaseModel):
    id: str = Field(..., max_length=100)
    title: str = Field(..., max_length=255)
    description: str = Field(..., max_length=100)
    difficulty: str = Field(..., max_length=50)
    topics: Optional[str]=None
    companies: Optional[str]=None
    constraints: Optional[str]=None
    examples: Optional[str]=None
    solution_code: Optional[str]=None
    hints: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStudyPlans(BaseModel):
    user_id: Union[int, float] = Field(...)
    plan_name: str = Field(..., max_length=255)
    start_date_dt: Optional[str]=None
    target_date_dt: Optional[str]=None
    daily_problem_quota: Optional[Union[int, float]]=None
    focus_topics: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    progress_percentage: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStudyPlansId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    plan_name: str = Field(..., max_length=255)
    start_date_dt: Optional[str]=None
    target_date_dt: Optional[str]=None
    daily_problem_quota: Optional[Union[int, float]]=None
    focus_topics: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    progress_percentage: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class DeleteMockInterviewSessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_mock_interview_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDesignAttemptsIdQueryParams(BaseModel):
    """Query parameter validation for get_design_attempts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDesignAttemptsIdQueryParams(BaseModel):
    """Query parameter validation for delete_design_attempts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserBookmarksIdQueryParams(BaseModel):
    """Query parameter validation for get_user_bookmarks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserBookmarksIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_bookmarks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMockInterviewSessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_mock_interview_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSystemDesignsIdQueryParams(BaseModel):
    """Query parameter validation for get_system_designs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSystemDesignsIdQueryParams(BaseModel):
    """Query parameter validation for delete_system_designs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStudyPlanTasksIdQueryParams(BaseModel):
    """Query parameter validation for get_study_plan_tasks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStudyPlanTasksIdQueryParams(BaseModel):
    """Query parameter validation for delete_study_plan_tasks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProblemAttemptsIdQueryParams(BaseModel):
    """Query parameter validation for get_problem_attempts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProblemAttemptsIdQueryParams(BaseModel):
    """Query parameter validation for delete_problem_attempts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProblemsIdQueryParams(BaseModel):
    """Query parameter validation for get_problems_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProblemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_problems_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStudyPlansIdQueryParams(BaseModel):
    """Query parameter validation for get_study_plans_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStudyPlansIdQueryParams(BaseModel):
    """Query parameter validation for delete_study_plans_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
