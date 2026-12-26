
import os
import secrets

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from pydantic import BaseModel

from src.owner.owner_assistant import answer_owner_question


router = APIRouter()
security = HTTPBasic()


def authenticate_owner(
    credentials: HTTPBasicCredentials = Depends(security)
):
    owner_username = os.getenv("OWNER_USERNAME")
    owner_password = os.getenv("OWNER_PASSWORD")

    if not owner_username or not owner_password:
        raise HTTPException(
            status_code=503,
            detail="Owner authentication is not configured."
        )

    username_valid = secrets.compare_digest(
        credentials.username,
        owner_username
    )

    password_valid = secrets.compare_digest(
        credentials.password,
        owner_password
    )

    if not (username_valid and password_valid):
        raise HTTPException(
            status_code=401,
            detail="Invalid owner username or password.",
            headers={"WWW-Authenticate": "Basic"}
        )

    return credentials.username


class OwnerChatRequest(BaseModel):
    message: str


@router.post("/owner-login")
def owner_login(
    username: str = Depends(authenticate_owner)
):
    return {
        "authenticated": True,
        "message": "Owner login successful."
    }


@router.post("/owner-chat")
def owner_chat(
    request: OwnerChatRequest,
    username: str = Depends(authenticate_owner)
):
    if not request.message.strip():
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty."
        )

    answer = answer_owner_question(request.message)

    return {
        "query": request.message,
        "answer": answer
    }
