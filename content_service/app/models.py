from sqlalchemy import Column, Integer, String, Text, DateTime, func
from app.db import Base 

class ContentDetail(Base):
    __tablename__ = "content_details"

    id = Column(Integer, primary_key=True)
    english_level = Column(String, nullable=False)
    preferred_language = Column(String, nullable=False, default="en")
    genre = Column(String, nullable=False)
    content_text = Column(Text, nullable=True)
    created_at = Column(DateTime, default=func.now())
