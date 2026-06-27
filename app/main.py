from fastapi import FastAPI
from fastapi.security import HTTPBearer
from fastapi.openapi.utils import get_openapi
from app.database import engine, Base
from app.routers import router
from app.routers.workouts import workout_router
from app.routers.reports import reports_router

Base.metadata.create_all(bind=engine)

security = HTTPBearer()

app = FastAPI(
    title="Workout Tracker API",
    description="""
## 💪 Workout Tracker API

A RESTful API for tracking workouts, exercises, and fitness progress.

### Features
- 🔐 **JWT Authentication** — secure signup, login, and protected routes
- 🏋️ **Workout Management** — create, update, delete, and schedule workouts
- 📊 **Progress Reports** — track volume, weekly activity, and exercise progress
- 🌱 **Exercise Library** — 33 seeded exercises across strength, cardio, and flexibility

### How to use
1. **Sign up** using `/auth/signup`
2. **Login** using `/auth/login` to get your JWT token
3. Click **Authorize 🔒** at the top and paste your token
4. Start creating workouts and tracking progress!
    """,
    version="1.0.0",
    contact={
        "name": "Shreya",
        "url": "https://github.com/Shreyaaaaaak",
    },
    license_info={
        "name": "MIT",
    },
)

app.include_router(router)
app.include_router(workout_router)
app.include_router(reports_router)


@app.get("/", tags=["Health"])
def root():
    """Check if the API is running"""
    return {"message": "Workout Tracker API is running", "version": "1.0.0", "docs": "/docs"}