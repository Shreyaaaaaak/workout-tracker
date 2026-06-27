from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Workout, WorkoutExercise, Exercise
from app.schemas import WorkoutCreate, WorkoutOut, WorkoutUpdate
from app.routers import get_current_user
from app.models import User
from datetime import datetime

workout_router = APIRouter(prefix="/workouts", tags=["Workouts"])


# --- Create Workout ---
@workout_router.post("/", response_model=WorkoutOut)
def create_workout(data: WorkoutCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    # validate all exercise IDs exist
    for ex in data.exercises:
        if not db.query(Exercise).filter(Exercise.id == ex.exercise_id).first():
            raise HTTPException(status_code=404, detail=f"Exercise {ex.exercise_id} not found")

    workout = Workout(
        user_id=current_user.id,
        title=data.title,
        notes=data.notes,
        scheduled_at=data.scheduled_at
    )
    db.add(workout)
    db.flush()  # get workout.id without committing yet

    for ex in data.exercises:
        we = WorkoutExercise(
            workout_id=workout.id,
            exercise_id=ex.exercise_id,
            sets=ex.sets,
            reps=ex.reps,
            weight_kg=ex.weight_kg
        )
        db.add(we)

    db.commit()
    db.refresh(workout)
    return workout


# --- List all workouts for current user ---
@workout_router.get("/", response_model=list[WorkoutOut])
def list_workouts(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    workouts = (
        db.query(Workout)
        .filter(Workout.user_id == current_user.id)
        .order_by(Workout.scheduled_at.asc())
        .all()
    )
    return workouts


# --- Get single workout ---
@workout_router.get("/{workout_id}", response_model=WorkoutOut)
def get_workout(workout_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    workout = db.query(Workout).filter(Workout.id == workout_id, Workout.user_id == current_user.id).first()
    if not workout:
        raise HTTPException(status_code=404, detail="Workout not found")
    return workout


# --- Update Workout ---
@workout_router.put("/{workout_id}", response_model=WorkoutOut)
def update_workout(workout_id: int, data: WorkoutUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    workout = db.query(Workout).filter(Workout.id == workout_id, Workout.user_id == current_user.id).first()
    if not workout:
        raise HTTPException(status_code=404, detail="Workout not found")

    if data.title is not None:
        workout.title = data.title
    if data.notes is not None:
        workout.notes = data.notes
    if data.scheduled_at is not None:
        workout.scheduled_at = data.scheduled_at
    if data.completed_at is not None:
        workout.completed_at = data.completed_at

    # if exercises provided, replace them
    if data.exercises is not None:
        # delete old ones
        db.query(WorkoutExercise).filter(WorkoutExercise.workout_id == workout.id).delete()

        for ex in data.exercises:
            if not db.query(Exercise).filter(Exercise.id == ex.exercise_id).first():
                raise HTTPException(status_code=404, detail=f"Exercise {ex.exercise_id} not found")
            we = WorkoutExercise(
                workout_id=workout.id,
                exercise_id=ex.exercise_id,
                sets=ex.sets,
                reps=ex.reps,
                weight_kg=ex.weight_kg
            )
            db.add(we)

    db.commit()
    db.refresh(workout)
    return workout


# --- Delete Workout ---
@workout_router.delete("/{workout_id}")
def delete_workout(workout_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    workout = db.query(Workout).filter(Workout.id == workout_id, Workout.user_id == current_user.id).first()
    if not workout:
        raise HTTPException(status_code=404, detail="Workout not found")

    db.delete(workout)
    db.commit()
    return {"message": f"Workout '{workout.title}' deleted successfully"}


# --- List pending/active workouts ---
@workout_router.get("/status/pending", response_model=list[WorkoutOut])
def list_pending_workouts(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    workouts = (
        db.query(Workout)
        .filter(Workout.user_id == current_user.id, Workout.completed_at == None)
        .order_by(Workout.scheduled_at.asc())
        .all()
    )
    return workouts