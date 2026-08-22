from fastapi import FastAPI

from app.database.connection import Base, engine
from app.api.processes import router as process_router

from app.models.activity import Activity
from app.models.role import Role
from app.models.skill import Skill
from app.models.relationships import activity_roles, role_skills
from app.models.ai_opportunity import AIOpportunity
from app.models.process import Process


from app.api.activities import router as activity_router
from app.api.roles import router as role_router
from app.api.skills import router as skill_router
from app.api.analysis import router as analysis_router

from fastapi.middleware.cors import CORSMiddleware


Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="Enterprise AI Intelligence Platform",
    version="1.0.0"
)


app.include_router(process_router)
app.include_router(activity_router)
app.include_router(role_router)
app.include_router(skill_router)
app.include_router(analysis_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {
        "message": "Enterprise AI Intelligence Platform",
        "status": "running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }