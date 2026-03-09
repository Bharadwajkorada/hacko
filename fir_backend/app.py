from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database.db import engine
from models.base import Base

from routers import auth, incident, fir, police, admin

import models.user  # Ensure tables are created
import models.fir
import models.evidence

import logging

# Initialize FastAPI app
app = FastAPI(
    title="FIR Generation Backend",
    description="AI-powered Incident Reporting and FIR Generation platform.",
    version="1.0.0"
)

# Set up CORS
origins = [
    "http://localhost",
    "http://localhost:3000",
    "http://localhost:8000",
    "http://127.0.0.1",
    "http://127.0.0.1:3000",
    "*"  # In dev allow all. Adjust for production
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def on_startup():
    logging.info("Starting up database...")
    # Create tables simply for sqlite
    Base.metadata.create_all(bind=engine)

# Include routers
app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
app.include_router(incident.router, prefix="/incident", tags=["Incident Handling"])
app.include_router(fir.router, prefix="/fir", tags=["FIR Generation"])
app.include_router(police.router, prefix="/police", tags=["Police Dashboard"])
app.include_router(admin.router, prefix="/admin", tags=["Admin Operations"])

@app.get("/")
def read_root():
    return {"message": "Welcome to the FIR Generation API"}
