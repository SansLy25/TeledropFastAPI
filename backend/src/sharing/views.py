from fastapi import APIRouter

from core.db import SessionDp


sharing_rt = APIRouter(prefix="/sharing")


@sharing_rt.post("/user_list")
async def create_user_list(session: SessionDp):
    pass


@sharing_rt.get("/user_list")
async def get_user_lists(session: SessionDp):
    pass


@sharing_rt.get("/user_list/{object_id}")
async def get_user_list(session: SessionDp):
    pass


@sharing_rt.post("/user_list/{object_id}/invite")
async def create_invite(session: SessionDp):
    pass