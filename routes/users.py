from fastapi import APIRouter, HTTPException
from schemas.users import user
from services.users import create_user, user_exists


router = APIRouter(prefix="/users", tags=["users"])


@router.post("/")
def register_user(user: user):
    try:
        if user_exists(user.username):
            raise HTTPException(status_code=400, detail="username already exists")
        created = create_user(user)
        if created is None:
            raise HTTPException(status_code=400, detail="username already exists")
        return created
    except HTTPException:
        raise
    except Exception as e:
        # log full traceback and return 500 with message
        import logging
        logging.exception("Unexpected error in register_user")
        raise HTTPException(status_code=500, detail=str(e))