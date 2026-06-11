# Newsletter Platform

A microservices-based platform that delivers personalized weekly newsletters to subscribers using AI-generated content.

---

## Project Structure

```
newsletter/
├── user_service/                   # Subscriber registration & unsubscribe (FastAPI + HTML UI)
├── content_service/                # AI content generation via HuggingFace LLM
├── content_assignment_service/     # Matches subscribers to content by preference
├── payload_preparation_service/    # Builds the final send payload per subscriber
├── email_delivery_service/         # Pushes payloads to SQS queue
├── email_worker/                   # Polls SQS and sends emails via AWS SES
└── newsletter-infra/               # AWS CDK infrastructure definitions
```

Each service has its own `Dockerfile`, `docker-compose.yml`, `requirements.txt`, and `app/` package with `main.py`, `models.py`, `db.py`, and `config.py`.

---

## Flow

```
[User] --> user_service
            (subscribes with email, genre, english_level, preferred_language)
                |
                v
         [PostgreSQL DB]
         subscribers table

[Cron/Manual] --> content_service
                   (generates AI content for every genre × english_level × language combo)
                        |
                        v
                  content_details table

[Cron/Manual] --> content_assignment_service
                   (matches each active subscriber to the right content row)
                        |
                        v
                  subscriber_content_assignment table

[Cron/Manual] --> payload_preparation_service
                   (joins assignments with subscriber emails + content text)
                        |
                        v
                  weekly_flattened_send_payload table

[Cron/Manual] --> email_delivery_service
                   (reads payload table, attaches JWT unsubscribe token, pushes to SQS)
                        |
                        v
                  AWS SQS queue (emails_queue)

                        |
                        v
               email_worker (polls SQS)
                   (renders HTML email via Jinja2 template, sends via AWS SES)
                        |
                        v
                  [Subscriber inbox]
```

---

## Key Design Decisions

- **Personalization** — content is generated and matched on the combination of `genre`, `english_level`, and `preferred_language`.
- **Unsubscribe** — a signed JWT token is embedded in every email; `user_service` validates it on the unsubscribe route.
- **Local AWS** — SQS and SES run inside LocalStack for local development.
- **Shared DB** — all services read from and write to the same PostgreSQL instance (`newsletter_db`).

---

## Local Setup

### 1. Start infrastructure

```bash
# Shared Docker network
docker network create newsletter-network

# PostgreSQL
docker run -d \
  --name newsletter-db \
  --network newsletter-network \
  -e POSTGRES_USER=admin \
  -e POSTGRES_PASSWORD=admin \
  -e POSTGRES_DB=newsletter_db \
  -p 5432:5432 \
  -v newsletter-postgres-data:/var/lib/postgresql/data \
  postgres:15-alpine

# LocalStack (SQS + SES)
docker run -d \
  --name localstack-sqs \
  --network newsletter-network \
  -p 4566:4566 \
  -e SERVICES=sqs,ses,s3 \
  -e DEBUG=1 \
  -e AWS_DEFAULT_REGION=us-east-1 \
  -e DATA_DIR=/var/lib/localstack \
  -v localstack_data:/var/lib/localstack \
  localstack/localstack
```

### 2. Run a service

```bash
cd <service_directory>
docker-compose up --build
```

### 3. Run the pipeline manually (in order)

```
content_service           → generates content
content_assignment_service → assigns content to subscribers
payload_preparation_service → prepares send payload
email_delivery_service    → enqueues to SQS
email_worker              → sends emails
```
