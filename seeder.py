from app.database import SessionLocal, engine, Base
from app.models import Exercise

# Create tables if not already created
Base.metadata.create_all(bind=engine)

exercises = [
    # Strength - Chest
    {"name": "Bench Press", "description": "Lie on a bench and press a barbell upward.", "category": "strength", "muscle_group": "chest"},
    {"name": "Push Up", "description": "Bodyweight exercise pushing up from the floor.", "category": "strength", "muscle_group": "chest"},
    {"name": "Incline Dumbbell Press", "description": "Press dumbbells on an inclined bench.", "category": "strength", "muscle_group": "chest"},
    {"name": "Cable Fly", "description": "Use cables to fly motion targeting chest.", "category": "strength", "muscle_group": "chest"},

    # Strength - Back
    {"name": "Pull Up", "description": "Hang from a bar and pull your body up.", "category": "strength", "muscle_group": "back"},
    {"name": "Deadlift", "description": "Lift a barbell from the floor to hip level.", "category": "strength", "muscle_group": "back"},
    {"name": "Bent Over Row", "description": "Row a barbell toward your torso while bent over.", "category": "strength", "muscle_group": "back"},
    {"name": "Lat Pulldown", "description": "Pull a cable bar down to your chest.", "category": "strength", "muscle_group": "back"},

    # Strength - Legs
    {"name": "Squat", "description": "Lower your body by bending knees with a barbell on back.", "category": "strength", "muscle_group": "legs"},
    {"name": "Leg Press", "description": "Push weight away using legs on a leg press machine.", "category": "strength", "muscle_group": "legs"},
    {"name": "Romanian Deadlift", "description": "Hinge at hips with slight knee bend to target hamstrings.", "category": "strength", "muscle_group": "legs"},
    {"name": "Lunges", "description": "Step forward and lower your back knee toward the floor.", "category": "strength", "muscle_group": "legs"},

    # Strength - Shoulders
    {"name": "Overhead Press", "description": "Press a barbell overhead from shoulder height.", "category": "strength", "muscle_group": "shoulders"},
    {"name": "Lateral Raise", "description": "Raise dumbbells to the side to shoulder height.", "category": "strength", "muscle_group": "shoulders"},
    {"name": "Front Raise", "description": "Raise dumbbells in front of you to shoulder height.", "category": "strength", "muscle_group": "shoulders"},

    # Strength - Arms
    {"name": "Bicep Curl", "description": "Curl a dumbbell or barbell toward your shoulder.", "category": "strength", "muscle_group": "arms"},
    {"name": "Tricep Dip", "description": "Lower and raise your body using parallel bars.", "category": "strength", "muscle_group": "arms"},
    {"name": "Hammer Curl", "description": "Curl dumbbells with a neutral grip.", "category": "strength", "muscle_group": "arms"},

    # Strength - Core
    {"name": "Plank", "description": "Hold a push-up position on forearms for time.", "category": "strength", "muscle_group": "core"},
    {"name": "Crunches", "description": "Lie on your back and curl your torso upward.", "category": "strength", "muscle_group": "core"},
    {"name": "Leg Raise", "description": "Raise straight legs to 90 degrees while lying down.", "category": "strength", "muscle_group": "core"},

    # Cardio
    {"name": "Running", "description": "Run at a steady or varying pace.", "category": "cardio", "muscle_group": None},
    {"name": "Cycling", "description": "Ride a stationary or outdoor bicycle.", "category": "cardio", "muscle_group": None},
    {"name": "Jump Rope", "description": "Skip rope continuously for cardio endurance.", "category": "cardio", "muscle_group": None},
    {"name": "Burpees", "description": "Full body movement combining squat, plank, and jump.", "category": "cardio", "muscle_group": None},
    {"name": "Mountain Climbers", "description": "Alternate driving knees to chest in plank position.", "category": "cardio", "muscle_group": None},
    {"name": "Rowing Machine", "description": "Row on a machine for full body cardio.", "category": "cardio", "muscle_group": None},

    # Flexibility
    {"name": "Hamstring Stretch", "description": "Stretch the back of your legs by reaching for toes.", "category": "flexibility", "muscle_group": "legs"},
    {"name": "Hip Flexor Stretch", "description": "Lunge forward to stretch the front of the hip.", "category": "flexibility", "muscle_group": "legs"},
    {"name": "Shoulder Cross Stretch", "description": "Pull one arm across your chest to stretch shoulder.", "category": "flexibility", "muscle_group": "shoulders"},
    {"name": "Cat Cow Stretch", "description": "Alternate arching and rounding the spine on all fours.", "category": "flexibility", "muscle_group": "core"},
    {"name": "Child's Pose", "description": "Sit back on heels and extend arms forward on the floor.", "category": "flexibility", "muscle_group": "back"},
    {"name": "Pigeon Pose", "description": "Hip opener stretch from yoga.", "category": "flexibility", "muscle_group": "legs"},
]


def seed():
    db = SessionLocal()
    try:
        # Check if already seeded
        existing = db.query(Exercise).count()
        if existing > 0:
            print(f"Database already has {existing} exercises. Skipping seed.")
            return

        for ex in exercises:
            exercise = Exercise(**ex)
            db.add(exercise)

        db.commit()
        print(f"✅ Successfully seeded {len(exercises)} exercises!")

    except Exception as e:
        db.rollback()
        print(f"❌ Error seeding: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    seed()