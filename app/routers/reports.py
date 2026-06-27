from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.models import Workout, WorkoutExercise, Exercise
from app.routers import get_current_user
from app.models import User
from datetime import datetime, timedelta

reports_router = APIRouter(prefix="/reports", tags=["Reports"])


@reports_router.get("/summary")
def get_summary(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Overall workout summary for the user"""

    total_workouts = db.query(Workout).filter(Workout.user_id == current_user.id).count()

    completed_workouts = db.query(Workout).filter(
        Workout.user_id == current_user.id,
        Workout.completed_at != None
    ).count()

    pending_workouts = db.query(Workout).filter(
        Workout.user_id == current_user.id,
        Workout.completed_at == None
    ).count()

    # total volume = sum of (sets * reps * weight) across all workouts
    workout_ids = [w.id for w in db.query(Workout.id).filter(Workout.user_id == current_user.id).all()]

    total_volume = 0
    if workout_ids:
        exercises = db.query(WorkoutExercise).filter(
            WorkoutExercise.workout_id.in_(workout_ids),
            WorkoutExercise.weight_kg != None
        ).all()
        total_volume = sum(e.sets * e.reps * e.weight_kg for e in exercises)

    return {
        "total_workouts": total_workouts,
        "completed_workouts": completed_workouts,
        "pending_workouts": pending_workouts,
        "total_volume_kg": round(total_volume, 2)
    }


@reports_router.get("/weekly")
def get_weekly_report(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Workouts done in the last 7 days"""

    seven_days_ago = datetime.utcnow() - timedelta(days=7)

    workouts = db.query(Workout).filter(
        Workout.user_id == current_user.id,
        Workout.created_at >= seven_days_ago
    ).order_by(Workout.created_at.desc()).all()

    result = []
    for w in workouts:
        volume = sum(
            e.sets * e.reps * e.weight_kg
            for e in w.workout_exercises
            if e.weight_kg is not None
        )
        result.append({
            "id": w.id,
            "title": w.title,
            "scheduled_at": w.scheduled_at,
            "completed_at": w.completed_at,
            "status": "completed" if w.completed_at else "pending",
            "volume_kg": round(volume, 2)
        })

    return {
        "period": "last_7_days",
        "total_workouts": len(result),
        "workouts": result
    }


@reports_router.get("/exercises/most-used")
def most_used_exercises(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Top 5 most used exercises"""

    workout_ids = [w.id for w in db.query(Workout.id).filter(Workout.user_id == current_user.id).all()]

    if not workout_ids:
        return {"most_used_exercises": []}

    results = (
        db.query(Exercise.name, func.count(WorkoutExercise.id).label("count"))
        .join(WorkoutExercise, WorkoutExercise.exercise_id == Exercise.id)
        .filter(WorkoutExercise.workout_id.in_(workout_ids))
        .group_by(Exercise.name)
        .order_by(func.count(WorkoutExercise.id).desc())
        .limit(5)
        .all()
    )

    return {
        "most_used_exercises": [{"exercise": r.name, "times_used": r.count} for r in results]
    }


@reports_router.get("/progress/{exercise_id}")
def exercise_progress(exercise_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Track weight progress for a specific exercise over time"""

    workout_ids = [w.id for w in db.query(Workout.id).filter(Workout.user_id == current_user.id).all()]

    if not workout_ids:
        return {"progress": []}

    exercise = db.query(Exercise).filter(Exercise.id == exercise_id).first()
    if not exercise:
        return {"error": "Exercise not found"}

    entries = (
        db.query(WorkoutExercise, Workout.scheduled_at, Workout.created_at)
        .join(Workout, Workout.id == WorkoutExercise.workout_id)
        .filter(
            WorkoutExercise.workout_id.in_(workout_ids),
            WorkoutExercise.exercise_id == exercise_id
        )
        .order_by(Workout.created_at.asc())
        .all()
    )

    progress = []
    for we, scheduled_at, created_at in entries:
        progress.append({
            "date": scheduled_at or created_at,
            "sets": we.sets,
            "reps": we.reps,
            "weight_kg": we.weight_kg,
            "volume_kg": round(we.sets * we.reps * (we.weight_kg or 0), 2)
        })

    return {
        "exercise": exercise.name,
        "progress": progress
    }