"""
AgriHelper  ·  FastAPI Application Entry Point
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os

from backend.core.database import engine, Base
from backend.routes import auth, learner, farmer, buyer, sensor, messages

# ── Create tables if they don't exist (use schema.sql for production) ──
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AgriHelper API",
    version="1.0.0",
    description="Agricultural management platform for Learners, Farmers, Premium Farmers, and Buyers",
)

# ── CORS ───────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # tighten in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Static files ───────────────────────────────────────────────────────
static_dir = os.path.join(os.path.dirname(__file__), "frontend", "static")
app.mount("/static", StaticFiles(directory=static_dir), name="static")

# ── API Routers ────────────────────────────────────────────────────────
app.include_router(auth.router,     prefix="/api/auth",    tags=["Auth"])
app.include_router(learner.router,  prefix="/api/learner", tags=["Learner"])
app.include_router(farmer.router,   prefix="/api/farmer",  tags=["Farmer"])
app.include_router(buyer.router,    prefix="/api/buyer",   tags=["Buyer"])
app.include_router(sensor.router,   prefix="/api/sensor",  tags=["Sensor"])
app.include_router(messages.router, prefix="/api/messages",tags=["Messages"])


# ── Serve frontend HTML pages ──────────────────────────────────────────
templates_dir = os.path.join(os.path.dirname(__file__), "frontend", "templates")

@app.get("/")
def root():
    return FileResponse(os.path.join(templates_dir, "auth", "login.html"))

@app.get("/register")
def register_page():
    return FileResponse(os.path.join(templates_dir, "auth", "register.html"))

@app.get("/dashboard/learner")
def learner_dashboard():
    return FileResponse(os.path.join(templates_dir, "learner", "dashboard.html"))

@app.get("/dashboard/farmer")
def farmer_dashboard():
    return FileResponse(os.path.join(templates_dir, "farmer", "dashboard.html"))

@app.get("/dashboard/premium_farmer")
def premium_farmer_dashboard():
    return FileResponse(os.path.join(templates_dir, "premium_farmer", "dashboard.html"))

@app.get("/dashboard/buyer")
def buyer_dashboard():
    return FileResponse(os.path.join(templates_dir, "buyer", "dashboard.html"))
