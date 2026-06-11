from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import HTMLResponse
from jose import jwt, JWTError, ExpiredSignatureError
from sqlalchemy.orm import Session

from app.core.config import UNSUBSCRIBE_SECRET_KEY, TOKEN_ALGORITHM
from app.models.user import Subscriber
from app.core.db import get_db

router = APIRouter()

@router.get("/unsubscribe", response_class=HTMLResponse)
def unsubscribe(token: str, db: Session = Depends(get_db)):
    try:
        payload = jwt.decode(token, UNSUBSCRIBE_SECRET_KEY, algorithms=[TOKEN_ALGORITHM])
        email = payload.get("sub")
        if not email:
            raise HTTPException(status_code=400, detail="Invalid token")
    except ExpiredSignatureError:
        return HTMLResponse("This unsubscribe link has expired.")
    except JWTError:
        raise HTTPException(status_code=400, detail="Invalid token")

    subscriber = (
        db.query(Subscriber)
        .filter(Subscriber.email == email)
        .first()
    )

    if subscriber and subscriber.status == "active":
        subscriber.status = "inactive"
        db.commit()

    return HTMLResponse("You have been unsubscribed successfully.")
