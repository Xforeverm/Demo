"""
@FileName       :controller.py
@Time           :2026/4/6 23:51
@Author         :XMAN
@Description:   :
"""
from fastapi import APIRouter
from fastapi import Query
from pydantic import TypeAdapter

from responses import ok
from schema import UserCreate, UserListOut, UserOut, UserUpdate
from service import (
    create_user,
    delete_user,
    get_user_detail,
    page_users,
    update_user_detail,
)

user_router = APIRouter(prefix='/user')


@user_router.post("", summary="创建用户")
def api_create_user(payload: UserCreate):
    user = create_user(payload)
    return ok(TypeAdapter(UserOut).validate_python(user))


@user_router.get("", summary="分页查询用户")
def api_list_users(
        page: int = Query(default=1, ge=1),
        page_size: int = Query(default=10, ge=1, le=100),
):
    total, items = page_users(page=page, page_size=page_size)
    out = {
        "meta": {"page": page, "page_size": page_size, "total": total},
        "items": items,
    }
    return ok(TypeAdapter(UserListOut).validate_python(out))


@user_router.get("/{user_id}", summary="查询用户详情")
def api_get_user(user_id: int):
    user = get_user_detail(user_id)
    return ok(TypeAdapter(UserOut).validate_python(user))


@user_router.put("/{user_id}", summary="更新用户")
def api_update_user(user_id: int, payload: UserUpdate):
    user = update_user_detail(user_id, payload)
    return ok(TypeAdapter(UserOut).validate_python(user))


@user_router.delete("/{user_id}", summary="软删除用户")
def api_delete_user(user_id: int):
    delete_user(user_id)
    return ok(message="Deleted")
