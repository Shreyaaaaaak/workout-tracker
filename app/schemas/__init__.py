from pydantic import BaseModel, EmailStr, ConfigDict
from typing import Optional
from datetime import datetime


# --- User Schemas ---
class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "username": "shreya",
                "email": "shreya@example.com",
                "password": "StrongPass123!"
            }
        }
    )


class UserOut(BaseModel):
    id: int
    username: str
    email: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class Token(BaseModel):
    access_token: str
    token_type: str

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "token_type": "bearer"
            }
        }
    )


class LoginRequest(BaseModel):
    email: str
    password: str

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "email": "shreya@example.com",
                "password": "StrongPass123!"
            }
        }
    )


# --- Workout Schemas ---
class WorkoutExerciseIn(BaseModel):
    exercise_id: int
    sets: int
    reps: int
    weight_kg: Optional[float] = None

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "exercise_id": 1,
                "sets": 4,
                "reps": 10,
                "weight_kg": 60.0
            }
        }
    )


class WorkoutCreate(BaseModel):
    title: str
    notes: Optional[str] = None
    scheduled_at: Optional[datetime] = None
    exercises: list[WorkoutExerciseIn]

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "title": "Morning Push Day",
                "notes": "Focus on chest and shoulders",
                "scheduled_at": "2026-07-01T07:00:00",
                "exercises": [
                    {"exercise_id": 1, "sets": 4, "reps": 10, "weight_kg": 60},
                    {"exercise_id": 2, "sets": 3, "reps": 15, "weight_kg": None},
                    {"exercise_id": 13, "sets": 3, "reps": 12, "weight_kg": 40}
                ]
            }
        }
    )


class WorkoutExerciseOut(BaseModel):
    id: int
    exercise_id: int
    sets: int
    reps: int
    weight_kg: Optional[float]

    model_config = ConfigDict(from_attributes=True)


class WorkoutOut(BaseModel):
    id: int
    title: str
    notes: Optional[str]
    scheduled_at: Optional[datetime]
    completed_at: Optional[datetime]
    created_at: datetime
    workout_exercises: list[WorkoutExerciseOut]

    model_config = ConfigDict(from_attributes=True)


class WorkoutUpdate(BaseModel):
    title: Optional[str] = None
    notes: Optional[str] = None
    scheduled_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    exercises: Optional[list[WorkoutExerciseIn]] = None

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "title": "Updated Workout Title",
                "notes": "Added more volume today",
                "completed_at": "2026-07-01T08:30:00"
            }
        }
    )