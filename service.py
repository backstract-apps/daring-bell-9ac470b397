from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJtaXRodW5iOTg2QGdtYWlsLmNvbSIsICJ1c2VyX2lkIjogIjg1YzMwNjgxMGFlNjRmODU5NDg3ODJhY2MzOTA0NzAyIiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMDEiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogIk1JVEhVTkIiLCAic2lnbnVwX3F1ZXN0aW9uIjogMywgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODQ5ODYxMjYsICJleHBpcnlfdGltZSI6IDE3ODQ5ODYxMjZ9kudrcWHntobkmz-jfck0RZweEElibEXIp1gA3Et0kjGRPeVpeLoKGJs0wmxwBO7AZ1IGD2nDYzRGpAq2Jc8-DQ",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_3e23c71c6e4749c0afac94b32fcdfca2",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_design_attempts(
    request: Request,
    db: Session,
):

    query = db.query(models.DesignAttempts)

    design_attempts_all = query.all()
    design_attempts_all = (
        [new_data.to_dict() for new_data in design_attempts_all]
        if design_attempts_all
        else design_attempts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"design_attempts_all": design_attempts_all},
    }
    return res


async def delete_mock_interview_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MockInterviewSessions)
    query = query.filter(and_(models.MockInterviewSessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        mock_interview_sessions_deleted = record_to_delete.to_dict()
    else:
        mock_interview_sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mock_interview_sessions_deleted": mock_interview_sessions_deleted},
    }
    return res


async def put_user_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    target_company: str = raw_data.target_company
    target_role: str = raw_data.target_role
    interview_date_dt: str = convert_to_datetime(raw_data.interview_date_dt)
    streak_count: Union[int, float] = raw_data.streak_count
    readiness_score: Union[int, float] = raw_data.readiness_score
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))
    user_profiles_edited_record = query.first()

    if user_profiles_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "target_role": target_role,
            "display_name": display_name,
            "streak_count": streak_count,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "target_company": target_company,
            "readiness_score": readiness_score,
            "interview_date_dt": interview_date_dt,
        }.items():
            setattr(user_profiles_edited_record, key, value)

        db.commit()

        db.refresh(user_profiles_edited_record)

        user_profiles_edited_record = (
            user_profiles_edited_record.to_dict()
            if hasattr(user_profiles_edited_record, "to_dict")
            else vars(user_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_edited_record": user_profiles_edited_record},
    }
    return res


async def delete_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_profiles_deleted = record_to_delete.to_dict()
    else:
        user_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_deleted": user_profiles_deleted},
    }
    return res


async def get_problem_attempts(
    request: Request,
    db: Session,
):

    query = db.query(models.ProblemAttempts)

    problem_attempts_all = query.all()
    problem_attempts_all = (
        [new_data.to_dict() for new_data in problem_attempts_all]
        if problem_attempts_all
        else problem_attempts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"problem_attempts_all": problem_attempts_all},
    }
    return res


async def get_design_attempts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DesignAttempts)
    query = query.filter(and_(models.DesignAttempts.id == id))

    design_attempts_one = query.first()

    design_attempts_one = (
        (
            design_attempts_one.to_dict()
            if hasattr(design_attempts_one, "to_dict")
            else vars(design_attempts_one)
        )
        if design_attempts_one
        else design_attempts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"design_attempts_one": design_attempts_one},
    }
    return res


async def post_design_attempts(
    request: Request,
    db: Session,
    raw_data: schemas.PostDesignAttempts,
):
    user_id: Union[int, float] = raw_data.user_id
    system_design_id: Union[int, float] = raw_data.system_design_id
    notes: str = raw_data.notes
    reviewed_at_dt: str = convert_to_datetime(raw_data.reviewed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "notes": notes,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "reviewed_at_dt": reviewed_at_dt,
        "system_design_id": system_design_id,
    }
    new_design_attempts = models.DesignAttempts(**record_to_be_added)
    db.add(new_design_attempts)
    db.commit()
    db.refresh(new_design_attempts)
    design_attempts_inserted_record = new_design_attempts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"design_attempts_inserted_record": design_attempts_inserted_record},
    }
    return res


async def get_study_plan_tasks(
    request: Request,
    db: Session,
):

    query = db.query(models.StudyPlanTasks)

    study_plan_tasks_all = query.all()
    study_plan_tasks_all = (
        [new_data.to_dict() for new_data in study_plan_tasks_all]
        if study_plan_tasks_all
        else study_plan_tasks_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_plan_tasks_all": study_plan_tasks_all},
    }
    return res


async def get_study_plans(
    request: Request,
    db: Session,
):

    query = db.query(models.StudyPlans)

    study_plans_all = query.all()
    study_plans_all = (
        [new_data.to_dict() for new_data in study_plans_all]
        if study_plans_all
        else study_plans_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_plans_all": study_plans_all},
    }
    return res


async def put_design_attempts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDesignAttemptsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    system_design_id: Union[int, float] = raw_data.system_design_id
    notes: str = raw_data.notes
    reviewed_at_dt: str = convert_to_datetime(raw_data.reviewed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.DesignAttempts)
    query = query.filter(and_(models.DesignAttempts.id == id))
    design_attempts_edited_record = query.first()

    if design_attempts_edited_record:
        for key, value in {
            "id": id,
            "notes": notes,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "reviewed_at_dt": reviewed_at_dt,
            "system_design_id": system_design_id,
        }.items():
            setattr(design_attempts_edited_record, key, value)

        db.commit()

        db.refresh(design_attempts_edited_record)

        design_attempts_edited_record = (
            design_attempts_edited_record.to_dict()
            if hasattr(design_attempts_edited_record, "to_dict")
            else vars(design_attempts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"design_attempts_edited_record": design_attempts_edited_record},
    }
    return res


async def get_problems(
    request: Request,
    db: Session,
):

    query = db.query(models.Problems)

    problems_all = query.all()
    problems_all = (
        [new_data.to_dict() for new_data in problems_all]
        if problems_all
        else problems_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"problems_all": problems_all},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """utsOrvKRUTIaq18QBctPTYFav7s2kdodGHHqLFoicoQ="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def delete_design_attempts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DesignAttempts)
    query = query.filter(and_(models.DesignAttempts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        design_attempts_deleted = record_to_delete.to_dict()
    else:
        design_attempts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"design_attempts_deleted": design_attempts_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res


async def get_user_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.UserProfiles)

    user_profiles_all = query.all()
    user_profiles_all = (
        [new_data.to_dict() for new_data in user_profiles_all]
        if user_profiles_all
        else user_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_all": user_profiles_all},
    }
    return res


async def get_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    user_profiles_one = query.first()

    user_profiles_one = (
        (
            user_profiles_one.to_dict()
            if hasattr(user_profiles_one, "to_dict")
            else vars(user_profiles_one)
        )
        if user_profiles_one
        else user_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_one": user_profiles_one},
    }
    return res


async def post_user_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    target_company: str = raw_data.target_company
    target_role: str = raw_data.target_role
    interview_date_dt: str = convert_to_datetime(raw_data.interview_date_dt)
    streak_count: Union[int, float] = raw_data.streak_count
    readiness_score: Union[int, float] = raw_data.readiness_score
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "target_role": target_role,
        "display_name": display_name,
        "streak_count": streak_count,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "target_company": target_company,
        "readiness_score": readiness_score,
        "interview_date_dt": interview_date_dt,
    }
    new_user_profiles = models.UserProfiles(**record_to_be_added)
    db.add(new_user_profiles)
    db.commit()
    db.refresh(new_user_profiles)
    user_profiles_inserted_record = new_user_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_inserted_record": user_profiles_inserted_record},
    }
    return res


async def get_user_bookmarks(
    request: Request,
    db: Session,
):

    query = db.query(models.UserBookmarks)

    user_bookmarks_all = query.all()
    user_bookmarks_all = (
        [new_data.to_dict() for new_data in user_bookmarks_all]
        if user_bookmarks_all
        else user_bookmarks_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_bookmarks_all": user_bookmarks_all},
    }
    return res


async def get_user_bookmarks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserBookmarks)
    query = query.filter(and_(models.UserBookmarks.id == id))

    user_bookmarks_one = query.first()

    user_bookmarks_one = (
        (
            user_bookmarks_one.to_dict()
            if hasattr(user_bookmarks_one, "to_dict")
            else vars(user_bookmarks_one)
        )
        if user_bookmarks_one
        else user_bookmarks_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_bookmarks_one": user_bookmarks_one},
    }
    return res


async def post_user_bookmarks(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserBookmarks,
):
    user_id: Union[int, float] = raw_data.user_id
    problem_id: Union[int, float] = raw_data.problem_id
    system_design_id: Union[int, float] = raw_data.system_design_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "problem_id": problem_id,
        "created_at_dt": created_at_dt,
        "system_design_id": system_design_id,
    }
    new_user_bookmarks = models.UserBookmarks(**record_to_be_added)
    db.add(new_user_bookmarks)
    db.commit()
    db.refresh(new_user_bookmarks)
    user_bookmarks_inserted_record = new_user_bookmarks.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_bookmarks_inserted_record": user_bookmarks_inserted_record},
    }
    return res


async def put_user_bookmarks_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserBookmarksId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    problem_id: Union[int, float] = raw_data.problem_id
    system_design_id: Union[int, float] = raw_data.system_design_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.UserBookmarks)
    query = query.filter(and_(models.UserBookmarks.id == id))
    user_bookmarks_edited_record = query.first()

    if user_bookmarks_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "problem_id": problem_id,
            "created_at_dt": created_at_dt,
            "system_design_id": system_design_id,
        }.items():
            setattr(user_bookmarks_edited_record, key, value)

        db.commit()

        db.refresh(user_bookmarks_edited_record)

        user_bookmarks_edited_record = (
            user_bookmarks_edited_record.to_dict()
            if hasattr(user_bookmarks_edited_record, "to_dict")
            else vars(user_bookmarks_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_bookmarks_edited_record": user_bookmarks_edited_record},
    }
    return res


async def delete_user_bookmarks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserBookmarks)
    query = query.filter(and_(models.UserBookmarks.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_bookmarks_deleted = record_to_delete.to_dict()
    else:
        user_bookmarks_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_bookmarks_deleted": user_bookmarks_deleted},
    }
    return res


async def get_mock_interview_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.MockInterviewSessions)

    mock_interview_sessions_all = query.all()
    mock_interview_sessions_all = (
        [new_data.to_dict() for new_data in mock_interview_sessions_all]
        if mock_interview_sessions_all
        else mock_interview_sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mock_interview_sessions_all": mock_interview_sessions_all},
    }
    return res


async def get_mock_interview_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MockInterviewSessions)
    query = query.filter(and_(models.MockInterviewSessions.id == id))

    mock_interview_sessions_one = query.first()

    mock_interview_sessions_one = (
        (
            mock_interview_sessions_one.to_dict()
            if hasattr(mock_interview_sessions_one, "to_dict")
            else vars(mock_interview_sessions_one)
        )
        if mock_interview_sessions_one
        else mock_interview_sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mock_interview_sessions_one": mock_interview_sessions_one},
    }
    return res


async def post_mock_interview_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostMockInterviewSessions,
):
    user_id: Union[int, float] = raw_data.user_id
    session_type: str = raw_data.session_type
    problem_id: Union[int, float] = raw_data.problem_id
    system_design_id: Union[int, float] = raw_data.system_design_id
    duration_seconds: Union[int, float] = raw_data.duration_seconds
    hints_used_count: Union[int, float] = raw_data.hints_used_count
    feedback: str = raw_data.feedback
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "feedback": feedback,
        "problem_id": problem_id,
        "session_type": session_type,
        "created_at_dt": created_at_dt,
        "started_at_dt": started_at_dt,
        "completed_at_dt": completed_at_dt,
        "duration_seconds": duration_seconds,
        "hints_used_count": hints_used_count,
        "system_design_id": system_design_id,
    }
    new_mock_interview_sessions = models.MockInterviewSessions(**record_to_be_added)
    db.add(new_mock_interview_sessions)
    db.commit()
    db.refresh(new_mock_interview_sessions)
    mock_interview_sessions_inserted_record = new_mock_interview_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "mock_interview_sessions_inserted_record": mock_interview_sessions_inserted_record
        },
    }
    return res


async def put_mock_interview_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMockInterviewSessionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    session_type: str = raw_data.session_type
    problem_id: Union[int, float] = raw_data.problem_id
    system_design_id: Union[int, float] = raw_data.system_design_id
    duration_seconds: Union[int, float] = raw_data.duration_seconds
    hints_used_count: Union[int, float] = raw_data.hints_used_count
    feedback: str = raw_data.feedback
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.MockInterviewSessions)
    query = query.filter(and_(models.MockInterviewSessions.id == id))
    mock_interview_sessions_edited_record = query.first()

    if mock_interview_sessions_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "feedback": feedback,
            "problem_id": problem_id,
            "session_type": session_type,
            "created_at_dt": created_at_dt,
            "started_at_dt": started_at_dt,
            "completed_at_dt": completed_at_dt,
            "duration_seconds": duration_seconds,
            "hints_used_count": hints_used_count,
            "system_design_id": system_design_id,
        }.items():
            setattr(mock_interview_sessions_edited_record, key, value)

        db.commit()

        db.refresh(mock_interview_sessions_edited_record)

        mock_interview_sessions_edited_record = (
            mock_interview_sessions_edited_record.to_dict()
            if hasattr(mock_interview_sessions_edited_record, "to_dict")
            else vars(mock_interview_sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "mock_interview_sessions_edited_record": mock_interview_sessions_edited_record
        },
    }
    return res


async def get_system_designs(
    request: Request,
    db: Session,
):

    query = db.query(models.SystemDesigns)

    system_designs_all = query.all()
    system_designs_all = (
        [new_data.to_dict() for new_data in system_designs_all]
        if system_designs_all
        else system_designs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"system_designs_all": system_designs_all},
    }
    return res


async def get_system_designs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SystemDesigns)
    query = query.filter(and_(models.SystemDesigns.id == id))

    system_designs_one = query.first()

    system_designs_one = (
        (
            system_designs_one.to_dict()
            if hasattr(system_designs_one, "to_dict")
            else vars(system_designs_one)
        )
        if system_designs_one
        else system_designs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"system_designs_one": system_designs_one},
    }
    return res


async def post_system_designs(
    request: Request,
    db: Session,
    raw_data: schemas.PostSystemDesigns,
):
    title: str = raw_data.title
    category: str = raw_data.category
    description: str = raw_data.description
    content: str = raw_data.content
    difficulty: str = raw_data.difficulty
    tags: str = raw_data.tags
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "tags": tags,
        "title": title,
        "content": content,
        "category": category,
        "difficulty": difficulty,
        "description": description,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_system_designs = models.SystemDesigns(**record_to_be_added)
    db.add(new_system_designs)
    db.commit()
    db.refresh(new_system_designs)
    system_designs_inserted_record = new_system_designs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"system_designs_inserted_record": system_designs_inserted_record},
    }
    return res


async def put_system_designs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSystemDesignsId,
):
    id: str = raw_data.id
    title: str = raw_data.title
    category: str = raw_data.category
    description: str = raw_data.description
    content: str = raw_data.content
    difficulty: str = raw_data.difficulty
    tags: str = raw_data.tags
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.SystemDesigns)
    query = query.filter(and_(models.SystemDesigns.id == id))
    system_designs_edited_record = query.first()

    if system_designs_edited_record:
        for key, value in {
            "id": id,
            "tags": tags,
            "title": title,
            "content": content,
            "category": category,
            "difficulty": difficulty,
            "description": description,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(system_designs_edited_record, key, value)

        db.commit()

        db.refresh(system_designs_edited_record)

        system_designs_edited_record = (
            system_designs_edited_record.to_dict()
            if hasattr(system_designs_edited_record, "to_dict")
            else vars(system_designs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"system_designs_edited_record": system_designs_edited_record},
    }
    return res


async def delete_system_designs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SystemDesigns)
    query = query.filter(and_(models.SystemDesigns.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        system_designs_deleted = record_to_delete.to_dict()
    else:
        system_designs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"system_designs_deleted": system_designs_deleted},
    }
    return res


async def get_study_plan_tasks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StudyPlanTasks)
    query = query.filter(and_(models.StudyPlanTasks.id == id))

    study_plan_tasks_one = query.first()

    study_plan_tasks_one = (
        (
            study_plan_tasks_one.to_dict()
            if hasattr(study_plan_tasks_one, "to_dict")
            else vars(study_plan_tasks_one)
        )
        if study_plan_tasks_one
        else study_plan_tasks_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_plan_tasks_one": study_plan_tasks_one},
    }
    return res


async def post_study_plan_tasks(
    request: Request,
    db: Session,
    raw_data: schemas.PostStudyPlanTasks,
):
    study_plan_id: Union[int, float] = raw_data.study_plan_id
    problem_id: Union[int, float] = raw_data.problem_id
    system_design_id: Union[int, float] = raw_data.system_design_id
    scheduled_date_dt: str = convert_to_datetime(raw_data.scheduled_date_dt)
    is_completed: Union[int, float] = raw_data.is_completed
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "problem_id": problem_id,
        "is_completed": is_completed,
        "created_at_dt": created_at_dt,
        "study_plan_id": study_plan_id,
        "system_design_id": system_design_id,
        "scheduled_date_dt": scheduled_date_dt,
    }
    new_study_plan_tasks = models.StudyPlanTasks(**record_to_be_added)
    db.add(new_study_plan_tasks)
    db.commit()
    db.refresh(new_study_plan_tasks)
    study_plan_tasks_inserted_record = new_study_plan_tasks.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_plan_tasks_inserted_record": study_plan_tasks_inserted_record},
    }
    return res


async def put_study_plan_tasks_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStudyPlanTasksId,
):
    id: str = raw_data.id
    study_plan_id: Union[int, float] = raw_data.study_plan_id
    problem_id: Union[int, float] = raw_data.problem_id
    system_design_id: Union[int, float] = raw_data.system_design_id
    scheduled_date_dt: str = convert_to_datetime(raw_data.scheduled_date_dt)
    is_completed: Union[int, float] = raw_data.is_completed
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.StudyPlanTasks)
    query = query.filter(and_(models.StudyPlanTasks.id == id))
    study_plan_tasks_edited_record = query.first()

    if study_plan_tasks_edited_record:
        for key, value in {
            "id": id,
            "problem_id": problem_id,
            "is_completed": is_completed,
            "created_at_dt": created_at_dt,
            "study_plan_id": study_plan_id,
            "system_design_id": system_design_id,
            "scheduled_date_dt": scheduled_date_dt,
        }.items():
            setattr(study_plan_tasks_edited_record, key, value)

        db.commit()

        db.refresh(study_plan_tasks_edited_record)

        study_plan_tasks_edited_record = (
            study_plan_tasks_edited_record.to_dict()
            if hasattr(study_plan_tasks_edited_record, "to_dict")
            else vars(study_plan_tasks_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_plan_tasks_edited_record": study_plan_tasks_edited_record},
    }
    return res


async def delete_study_plan_tasks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StudyPlanTasks)
    query = query.filter(and_(models.StudyPlanTasks.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        study_plan_tasks_deleted = record_to_delete.to_dict()
    else:
        study_plan_tasks_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_plan_tasks_deleted": study_plan_tasks_deleted},
    }
    return res


async def get_problem_attempts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProblemAttempts)
    query = query.filter(and_(models.ProblemAttempts.id == id))

    problem_attempts_one = query.first()

    problem_attempts_one = (
        (
            problem_attempts_one.to_dict()
            if hasattr(problem_attempts_one, "to_dict")
            else vars(problem_attempts_one)
        )
        if problem_attempts_one
        else problem_attempts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"problem_attempts_one": problem_attempts_one},
    }
    return res


async def post_problem_attempts(
    request: Request,
    db: Session,
    raw_data: schemas.PostProblemAttempts,
):
    user_id: Union[int, float] = raw_data.user_id
    problem_id: Union[int, float] = raw_data.problem_id
    status: str = raw_data.status
    code_submitted: str = raw_data.code_submitted
    language: str = raw_data.language
    time_taken_seconds: Union[int, float] = raw_data.time_taken_seconds
    hint_used: Union[int, float] = raw_data.hint_used
    notes: str = raw_data.notes
    next_review_date_dt: str = convert_to_datetime(raw_data.next_review_date_dt)
    attempted_at_dt: str = convert_to_datetime(raw_data.attempted_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "notes": notes,
        "status": status,
        "user_id": user_id,
        "language": language,
        "hint_used": hint_used,
        "problem_id": problem_id,
        "created_at_dt": created_at_dt,
        "code_submitted": code_submitted,
        "attempted_at_dt": attempted_at_dt,
        "time_taken_seconds": time_taken_seconds,
        "next_review_date_dt": next_review_date_dt,
    }
    new_problem_attempts = models.ProblemAttempts(**record_to_be_added)
    db.add(new_problem_attempts)
    db.commit()
    db.refresh(new_problem_attempts)
    problem_attempts_inserted_record = new_problem_attempts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"problem_attempts_inserted_record": problem_attempts_inserted_record},
    }
    return res


async def put_problem_attempts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProblemAttemptsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    problem_id: Union[int, float] = raw_data.problem_id
    status: str = raw_data.status
    code_submitted: str = raw_data.code_submitted
    language: str = raw_data.language
    time_taken_seconds: Union[int, float] = raw_data.time_taken_seconds
    hint_used: Union[int, float] = raw_data.hint_used
    notes: str = raw_data.notes
    next_review_date_dt: str = convert_to_datetime(raw_data.next_review_date_dt)
    attempted_at_dt: str = convert_to_datetime(raw_data.attempted_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ProblemAttempts)
    query = query.filter(and_(models.ProblemAttempts.id == id))
    problem_attempts_edited_record = query.first()

    if problem_attempts_edited_record:
        for key, value in {
            "id": id,
            "notes": notes,
            "status": status,
            "user_id": user_id,
            "language": language,
            "hint_used": hint_used,
            "problem_id": problem_id,
            "created_at_dt": created_at_dt,
            "code_submitted": code_submitted,
            "attempted_at_dt": attempted_at_dt,
            "time_taken_seconds": time_taken_seconds,
            "next_review_date_dt": next_review_date_dt,
        }.items():
            setattr(problem_attempts_edited_record, key, value)

        db.commit()

        db.refresh(problem_attempts_edited_record)

        problem_attempts_edited_record = (
            problem_attempts_edited_record.to_dict()
            if hasattr(problem_attempts_edited_record, "to_dict")
            else vars(problem_attempts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"problem_attempts_edited_record": problem_attempts_edited_record},
    }
    return res


async def delete_problem_attempts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProblemAttempts)
    query = query.filter(and_(models.ProblemAttempts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        problem_attempts_deleted = record_to_delete.to_dict()
    else:
        problem_attempts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"problem_attempts_deleted": problem_attempts_deleted},
    }
    return res


async def get_problems_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Problems)
    query = query.filter(and_(models.Problems.id == id))

    problems_one = query.first()

    problems_one = (
        (
            problems_one.to_dict()
            if hasattr(problems_one, "to_dict")
            else vars(problems_one)
        )
        if problems_one
        else problems_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"problems_one": problems_one},
    }
    return res


async def post_problems(
    request: Request,
    db: Session,
    raw_data: schemas.PostProblems,
):
    title: str = raw_data.title
    description: str = raw_data.description
    difficulty: str = raw_data.difficulty
    topics: str = raw_data.topics
    companies: str = raw_data.companies
    constraints: str = raw_data.constraints
    examples: str = raw_data.examples
    solution_code: str = raw_data.solution_code
    hints: str = raw_data.hints
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "hints": hints,
        "title": title,
        "topics": topics,
        "examples": examples,
        "companies": companies,
        "is_active": is_active,
        "difficulty": difficulty,
        "constraints": constraints,
        "description": description,
        "created_at_dt": created_at_dt,
        "solution_code": solution_code,
        "updated_at_dt": updated_at_dt,
    }
    new_problems = models.Problems(**record_to_be_added)
    db.add(new_problems)
    db.commit()
    db.refresh(new_problems)
    problems_inserted_record = new_problems.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"problems_inserted_record": problems_inserted_record},
    }
    return res


async def put_problems_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProblemsId,
):
    id: str = raw_data.id
    title: str = raw_data.title
    description: str = raw_data.description
    difficulty: str = raw_data.difficulty
    topics: str = raw_data.topics
    companies: str = raw_data.companies
    constraints: str = raw_data.constraints
    examples: str = raw_data.examples
    solution_code: str = raw_data.solution_code
    hints: str = raw_data.hints
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Problems)
    query = query.filter(and_(models.Problems.id == id))
    problems_edited_record = query.first()

    if problems_edited_record:
        for key, value in {
            "id": id,
            "hints": hints,
            "title": title,
            "topics": topics,
            "examples": examples,
            "companies": companies,
            "is_active": is_active,
            "difficulty": difficulty,
            "constraints": constraints,
            "description": description,
            "created_at_dt": created_at_dt,
            "solution_code": solution_code,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(problems_edited_record, key, value)

        db.commit()

        db.refresh(problems_edited_record)

        problems_edited_record = (
            problems_edited_record.to_dict()
            if hasattr(problems_edited_record, "to_dict")
            else vars(problems_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"problems_edited_record": problems_edited_record},
    }
    return res


async def delete_problems_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Problems)
    query = query.filter(and_(models.Problems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        problems_deleted = record_to_delete.to_dict()
    else:
        problems_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"problems_deleted": problems_deleted},
    }
    return res


async def get_study_plans_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StudyPlans)
    query = query.filter(and_(models.StudyPlans.id == id))

    study_plans_one = query.first()

    study_plans_one = (
        (
            study_plans_one.to_dict()
            if hasattr(study_plans_one, "to_dict")
            else vars(study_plans_one)
        )
        if study_plans_one
        else study_plans_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_plans_one": study_plans_one},
    }
    return res


async def post_study_plans(
    request: Request,
    db: Session,
    raw_data: schemas.PostStudyPlans,
):
    user_id: Union[int, float] = raw_data.user_id
    plan_name: str = raw_data.plan_name
    start_date_dt: str = convert_to_datetime(raw_data.start_date_dt)
    target_date_dt: str = convert_to_datetime(raw_data.target_date_dt)
    daily_problem_quota: Union[int, float] = raw_data.daily_problem_quota
    focus_topics: str = raw_data.focus_topics
    is_active: Union[int, float] = raw_data.is_active
    progress_percentage: Union[int, float] = raw_data.progress_percentage
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "is_active": is_active,
        "plan_name": plan_name,
        "focus_topics": focus_topics,
        "created_at_dt": created_at_dt,
        "start_date_dt": start_date_dt,
        "updated_at_dt": updated_at_dt,
        "target_date_dt": target_date_dt,
        "daily_problem_quota": daily_problem_quota,
        "progress_percentage": progress_percentage,
    }
    new_study_plans = models.StudyPlans(**record_to_be_added)
    db.add(new_study_plans)
    db.commit()
    db.refresh(new_study_plans)
    study_plans_inserted_record = new_study_plans.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_plans_inserted_record": study_plans_inserted_record},
    }
    return res


async def put_study_plans_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStudyPlansId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    plan_name: str = raw_data.plan_name
    start_date_dt: str = convert_to_datetime(raw_data.start_date_dt)
    target_date_dt: str = convert_to_datetime(raw_data.target_date_dt)
    daily_problem_quota: Union[int, float] = raw_data.daily_problem_quota
    focus_topics: str = raw_data.focus_topics
    is_active: Union[int, float] = raw_data.is_active
    progress_percentage: Union[int, float] = raw_data.progress_percentage
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.StudyPlans)
    query = query.filter(and_(models.StudyPlans.id == id))
    study_plans_edited_record = query.first()

    if study_plans_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "is_active": is_active,
            "plan_name": plan_name,
            "focus_topics": focus_topics,
            "created_at_dt": created_at_dt,
            "start_date_dt": start_date_dt,
            "updated_at_dt": updated_at_dt,
            "target_date_dt": target_date_dt,
            "daily_problem_quota": daily_problem_quota,
            "progress_percentage": progress_percentage,
        }.items():
            setattr(study_plans_edited_record, key, value)

        db.commit()

        db.refresh(study_plans_edited_record)

        study_plans_edited_record = (
            study_plans_edited_record.to_dict()
            if hasattr(study_plans_edited_record, "to_dict")
            else vars(study_plans_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_plans_edited_record": study_plans_edited_record},
    }
    return res


async def delete_study_plans_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StudyPlans)
    query = query.filter(and_(models.StudyPlans.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        study_plans_deleted = record_to_delete.to_dict()
    else:
        study_plans_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_plans_deleted": study_plans_deleted},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """utsOrvKRUTIaq18QBctPTYFav7s2kdodGHHqLFoicoQ="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """utsOrvKRUTIaq18QBctPTYFav7s2kdodGHHqLFoicoQ=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res
