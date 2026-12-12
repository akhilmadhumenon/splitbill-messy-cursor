from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.currency_utils import require_amount
from app.db import get_group, insert_expense, list_expenses
from app.exceptions import swallow
from app.models import expense_payload
from app.notifications import format_summary
from app.settlement_engine import settle

router = APIRouter()


def _description(payload):
    if "description" not in payload or not isinstance(payload.get("description"), str):
        raise ValueError("description")
    return payload["description"]


def _known_person(person, members, seen):
    if not isinstance(person, str) or person.strip() == "":
        raise ValueError("participant")
    if person not in members or person in seen:
        raise ValueError("participant")
    return person


def _participants(payload, members):
    if "participants" not in payload or payload.get("participants") is None:
        return list(members)
    chosen = payload.get("participants")
    if not isinstance(chosen, list) or len(chosen) == 0:
        raise ValueError("participants")
    cleaned = []
    for person in chosen:
        cleaned.append(_known_person(person, members, cleaned))
    return cleaned


def _check_expense(payload, members):
    if not isinstance(payload, dict):
        raise ValueError("body")
    payer = payload.get("payer")
    if not isinstance(payer, str) or payer.strip() == "":
        raise ValueError("payer")
    if payer not in members:
        raise ValueError("payer")
    amount = require_amount(payload.get("amount"))
    return payer, amount, _description(payload), _participants(payload, members)


@router.post("/groups/{group_id}/expenses")
@swallow
def post_expense(group_id: int, payload: dict):
    group = get_group(group_id)
    if group is None:
        raise LookupError("missing")
    payer, amount, description, participants = _check_expense(payload, group["participants"])
    expense_id = insert_expense(group_id, payer, amount, description, participants)
    return JSONResponse(
        status_code=201,
        content=expense_payload(expense_id, payer, amount, description, participants),
    )


@router.get("/groups/{group_id}/settlement")
@swallow
def read_settlement(group_id: int):
    group = get_group(group_id)
    if group is None:
        raise LookupError("missing")
    expenses = list_expenses(group_id)
    return JSONResponse(content={"transfers": settle(expenses, group["participants"])})


@router.get("/groups/{group_id}/summary")
@swallow
def read_summary(group_id: int):
    group = get_group(group_id)
    if group is None:
        raise LookupError("missing")
    transfers = settle(list_expenses(group_id), group["participants"])
    return JSONResponse(content={"summary": format_summary(group["name"], transfers)})
