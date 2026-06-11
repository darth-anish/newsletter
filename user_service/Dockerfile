FROM python:3.11-slim

WORKDIR /app

# Install system deps if needed (e.g., for psycopg2-binary you might add build tools)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy app
COPY app ./app

# Default command: run FastAPI on port 80
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "80"]
