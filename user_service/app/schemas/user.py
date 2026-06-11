from pydantic import BaseModel, EmailStr
from enum import Enum
from typing import Optional

class PreferredLanguage(str, Enum):
    EN = "en"
    ES = "es"
    TR = "tr"

class EnglishLevel(str, Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"

class Genre(str, Enum):
    WELLNESS = "wellness"
    LIFESTYLE = "lifestyle"
    ENTERTAINMENT = "entertainment"

class SubscribeRequest(BaseModel):
    email: EmailStr
    english_level: EnglishLevel
    preferred_language: PreferredLanguage = PreferredLanguage.EN
    genre: Genre = Genre.LIFESTYLE
    status: str = "active"
