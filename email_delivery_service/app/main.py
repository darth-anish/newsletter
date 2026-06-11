
from typing import List
import json
from datetime import datetime, timedelta, timezone
import os

from sqlalchemy.orm import Session
import boto3
from jose import jwt

from app.db import SessionLocal
from app.models import WeeklyFlattenedSendPayload
from app.config import SQS_QUEUE_URL, UNSUBSCRIBE_SECRET_KEY, TOKEN_ALGORITHM, AWS_REGION, SQS_ENDPOINT_URL


sqs = boto3.client(
    'sqs',
    region_name=AWS_REGION,
    endpoint_url=SQS_ENDPOINT_URL,
    aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID", "test"),
    aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY", "test"),
)

def create_unsubscribe_token(email: str) -> str:
    """
    Generate a JWT token for unsubscribe link.
    """
    expire = datetime.now(timezone.utc) + timedelta(days=30)
    payload = {
        "sub": email,
        "exp": expire
    }
    token = jwt.encode(payload, UNSUBSCRIBE_SECRET_KEY, algorithm=TOKEN_ALGORITHM)
    
    return token

def run(db: Session):
    rows = db.query(WeeklyFlattenedSendPayload).all()
    for row in rows:
        # get the unsubscribe token for each email
        token = create_unsubscribe_token(row.subscriber_email)
        message = {
            "user_id": row.subscriber_id,
            "email": row.subscriber_email,
            "content": row.content_text,
            "unsubscribe_token": token,
        }

        sqs.send_message(
            QueueUrl=SQS_QUEUE_URL,
            MessageBody=json.dumps(message)
        )

def get_or_create_queue(queue_name: str) -> str:
    # Idempotent pattern: try to create, then get URL
    sqs.create_queue(QueueName=queue_name)
    resp = sqs.get_queue_url(QueueName=queue_name)
    return resp["QueueUrl"]

if __name__ == "__main__":
    # sqs_queue_url = get_or_create_queue("emails_queue")
    # print("Queue URL:", sqs_queue_url)

    db = SessionLocal()
    run(db)
    db.close()
