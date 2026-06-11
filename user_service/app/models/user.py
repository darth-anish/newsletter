from sqlalchemy import Column, Integer, String, DateTime, func
from datetime import datetime
from app.core.db import Base # in the container shared in inside the /app

class Subscriber(Base):
    __tablename__ = "subscribers"

    id = Column(Integer, primary_key=True)
    email = Column(String, unique=True, nullable=False)
    english_level = Column(String, nullable=False)
    preferred_language = Column(String, nullable=False, default="en")
    genre = Column(String, nullable=False)
    status = Column(String, nullable=False, default="active")
    subscribed_at = Column(DateTime, default=func.now(), nullable=False)
