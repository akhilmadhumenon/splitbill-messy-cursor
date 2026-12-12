from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.db import get_group, insert_group
from app.exceptions import swallow
from app.models import group_payload

router = APIRouter()


def _given_name(value, label):
    if not isinstance(value, str) or value.strip() == "":
        raise ValueError(label)
    return value


def _require_name(payload):
    if not isinstance(payload, dict):
        raise ValueError("body")
    name = _given_name(payload.get("name"), "name")
    people = payload.get("participants")
    if not isinstance(people, list) or len(people) == 0:
        raise ValueError("participants")
    cleaned = []
    for person in people:
        given = _given_name(person, "participant")
        if given in cleaned:
            raise ValueError("duplicate")
        cleaned.append(given)
    return name, cleaned


@router.post("/groups")
@swallow
def post_group(payload: dict):
    name, participants = _require_name(payload)
    group_id = insert_group(name, participants)
    return JSONResponse(status_code=201, content=group_payload(group_id, name, participants))


@router.get("/groups/{group_id}")
@swallow
def read_group(group_id: int):
    group = get_group(group_id)
    if group is None:
        raise LookupError("missing")
    return JSONResponse(content=group)
