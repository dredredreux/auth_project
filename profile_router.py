from fastapi import APIRouter, Depends, HTTPException
from database import get_db
from models import ProfileOut, ProfileBase
import asyncpg
from auth import get_current_user

router = APIRouter(prefix="/profile", tags=["profile"])

@router.get("/me", response_model=ProfileOut)
async def get_my_profile(
    current_user: dict = Depends(get_current_user),
    db: asyncpg.Connection = Depends(get_db)
):
    profile = await db.fetchrow(
        "SELECT user_id, email, first_name, last_name FROM profiles WHERE user_id = $1",
        current_user["id"]
    )
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    return profile

@router.patch("/me", response_model=ProfileOut)
async def update_my_profile(
    update_data: ProfileBase,
    current_user: dict = Depends(get_current_user),
    db: asyncpg.Connection = Depends(get_db)
):
    update_fields = {}
    if update_data.first_name is not None:
        update_fields["first_name"] = update_data.first_name
    if update_data.last_name is not None:
        update_fields["last_name"] = update_data.last_name
    
    if not update_fields:
        raise HTTPException(status_code=400, detail="No data to update")
    
    set_clause = ", ".join([f"{field} = ${i+1}" for i, field in enumerate(update_fields.keys())])
    values = list(update_fields.values()) + [current_user["id"]]
    
    profile = await db.fetchrow(
        f"UPDATE profiles SET {set_clause} WHERE user_id = ${len(update_fields) + 1} RETURNING user_id, email, first_name, last_name",
        *values
    )
    return profile