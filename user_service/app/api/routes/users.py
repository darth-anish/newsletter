from fastapi import APIRouter, Request, Depends, Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from sqlalchemy.orm import Session
from app.core.db import get_db
from app.schemas.user import EnglishLevel, PreferredLanguage, Genre
from app.models.user import Subscriber


router = APIRouter()

templates = Jinja2Templates(directory="app/templates")

@router.get("/", response_class=HTMLResponse)
def get_home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@router.post("/subscribe", response_class=HTMLResponse)
def subscribe(
    request: Request,
    email: str = Form(...),
    english_level: str = Form(...),
    preferred_language: str = Form(...),
    genre: str = Form(None),
    db: Session = Depends(get_db)
):
    try:
        # Convert form strings to enums
        level = EnglishLevel(english_level)
        lang = PreferredLanguage(preferred_language)
        gen = Genre(genre) if genre else "lifestyle"
        
        # Check for existing subscriber
        existing = db.query(Subscriber).filter(Subscriber.email == email).first()
        if existing:
            return templates.TemplateResponse("index.html", {
                "request": request,
                "message": f"{email} is already subscribed.",
                "message_type": "info"
            })

        subscriber = Subscriber(
            email=email,
            english_level=level.value,
            preferred_language=lang.value,
            genre=gen.value,
            status="active"          
        )
        db.add(subscriber)
        db.commit()
        return templates.TemplateResponse("index.html", {
            "request": request,
            "message": f"Successfully subscribed {email}!",
            "message_type": "success"
        })
    except ValueError as e:
        return templates.TemplateResponse("index.html", {
            "request": request,
            "message": f"Invalid input: {str(e)}",
            "message_type": "error"
        })
    except Exception as e:
        return templates.TemplateResponse("index.html", {
            "request": request,
            "message": f"Error: {str(e)}",
            "message_type": "error"
        })
    