from __future__ import annotations
from typing import Any
from fastapi import APIRouter, Depends, Request
from ..auth.context import CallerContext, get_caller
from ..services.account_service import get_account_for_caller, patch_account, serialize_account

router = APIRouter(prefix='/v1/accounts', tags=['accounts'])

@router.get('/{user_id}')
def read_account(user_id: int, request: Request, caller: CallerContext = Depends(get_caller)) -> dict[str, Any]:
    with request.app.state.session_factory() as db:
        u = get_account_for_caller(db, caller, user_id)
        return serialize_account(u)

@router.patch('/{user_id}')
async def update_account(user_id: int, request: Request, caller: CallerContext = Depends(get_caller)) -> dict[str, Any]:
    payload = await request.json()
    with request.app.state.session_factory() as db:
        u = patch_account(db, caller, user_id, payload)
        return serialize_account(u)
