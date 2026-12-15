import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

import app.models.master
import app.models.user
from app.core.db_middleware import DBMiddleware
from app.core.master_db import MasterBase, engine
from app.routes import auth, setup
from app.services.module_loader import load_modules

MasterBase.metadata.create_all(bind=engine)

app = FastAPI(title="Mini ERP")

# Static files (UI)
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# CORS: explicit origins only (wildcard + credentials is insecure/invalid)
_origins = [o.strip() for o in os.getenv("CORS_ORIGINS", "http://localhost:8001,http://127.0.0.1:8001").split(",")]
app.add_middleware(
    CORSMiddleware,
    allow_origins=_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(DBMiddleware)

# Global routes
app.include_router(setup.router)
app.include_router(auth.router)

# Load modules dynamically (each module = router + model)
load_modules(app)


@app.get("/")
def root():
    return {"message": "ERP running"}


# UI routes
@app.get("/web/database/create")
def create_db_page():
    return FileResponse("app/static/create_db.html")


@app.get("/web/login")
def login_page():
    return FileResponse("app/static/login.html")


@app.get("/web/dashboard")
def dashboard_page():
    return FileResponse("app/static/dashboard.html")


@app.get("/web/module/{module_name}")
def open_module(module_name: str):
    return FileResponse("app/static/modules/base_module.html")
