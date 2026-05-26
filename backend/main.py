from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import engine, Base
from routers import auth, classrooms, students, grades, analytics, insights, export, settings, admin
from routers import notes

# Create all tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Student Performance Dashboard API",
    description="AI-Powered Student Performance Dashboard for Teachers",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(auth.router)
app.include_router(classrooms.router)
app.include_router(students.router)
app.include_router(grades.router)
app.include_router(analytics.router)
app.include_router(insights.router)
app.include_router(export.router)
app.include_router(settings.router)
app.include_router(admin.router)
app.include_router(notes.router)


@app.get("/")
def root():
    return {"message": "Student Performance Dashboard API", "version": "1.0.0"}


@app.get("/health")
def health():
    return {"status": "healthy"}
