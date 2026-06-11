import os

APP_ENV = os.getenv("APP_ENV", "local")
DEBUG = APP_ENV != "prod"

POSTGRES_USER = os.getenv("POSTGRES_USER")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD")
POSTGRES_DB = os.getenv("POSTGRES_DB")
DATABASE_URL = f"postgresql://{POSTGRES_USER}:{POSTGRES_PASSWORD}@newsletter-db:5432/{POSTGRES_DB}"

AWS_REGION = os.getenv("AWS_REGION", "eu-central-1")
UNSUBSCRIBE_SECRET_KEY = os.getenv("UNSUBSCRIBE_SECRET_KEY")
TOKEN_ALGORITHM = os.getenv("TOKEN_ALGORITHM")
HF_ACCESS_TOKEN = os.getenv("HF_ACCESS_TOKEN")
SQS_ENDPOINT_URL = os.getenv("SQS_ENDPOINT_URL")
SQS_QUEUE_URL = os.getenv("SQS_QUEUE_URL", "http://sqs.us-east-1.localhost.localstack.cloud:4566/000000000000/emails_queue")

DEFAULT_LANGUAGE = "en"
MAX_GENRES = 5