from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

# from app.core.db import Base, engine
from app.api.routes import health, users, unsubscribe

# from user_service_db import create_user, list_users

app = FastAPI(title="Newsletter API")

app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")

app.include_router(health.router)
app.include_router(users.router)
app.include_router(unsubscribe.router)

# @app.on_event("startup")
# def init_db():
#     if engine:
#         Base.metadata.create_all(bind=engine)
