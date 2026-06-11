from sqlalchemy import Column, Integer, String, Text, DateTime, func
from app.db import Base 

class SubscriberContentAssignment(Base):
    __tablename__ = "subscriber_content_assignment"

    id = Column(Integer, primary_key=True)
    subscriber_id = Column(Integer, nullable=False)
    content_id = Column(Integer, nullable=False)
    assigned_at = Column(DateTime, default=func.now())

class ContentDetail(Base):
    __tablename__ = "content_details"

    id = Column(Integer, primary_key=True)
    english_level = Column(String, nullable=False)
    preferred_language = Column(String, nullable=False, default="en")
    genre = Column(String, nullable=False)
    content_text = Column(Text, nullable=True)
    created_at = Column(DateTime, default=func.now())

class Subscriber(Base):
    __tablename__ = "subscribers"

    id = Column(Integer, primary_key=True)
    email = Column(String, unique=True, nullable=False)
    english_level = Column(String, nullable=False)
    preferred_language = Column(String, nullable=False, default="en")
    genre = Column(String, nullable=False)
    status = Column(String, nullable=False, default="active")
    subscribed_at = Column(DateTime, default=func.now(), nullable=False)

class WeeklyFlattenedSendPayload(Base):
    __tablename__ = "weekly_flattened_send_payload"

    id = Column(Integer, primary_key=True)
    subscriber_id = Column(Integer, nullable=False)
    content_text = Column(Text, nullable=True)
    subscriber_email = Column(String, unique=True, nullable=False)
