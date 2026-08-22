from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.skill import Skill
from app.schemas.skill import SkillCreate, SkillResponse


router = APIRouter(
    prefix="/skills",
    tags=["Skills"]
)


@router.post("/", response_model=SkillResponse)
def create_skill(
    data: SkillCreate,
    db: Session = Depends(get_db)
):
    existing_skill = db.query(Skill).filter(Skill.name == data.name).first()

    if existing_skill:
        raise HTTPException(
            status_code=400, detail="Skill already exists"
        )

    skill = Skill(
        name=data.name,
        category=data.category,
        description=data.description
    )

    db.add(skill)
    db.commit()
    db.refresh(skill)

    return skill


@router.get("/", response_model=list[SkillResponse])
def get_skills(
    db: Session = Depends(get_db)
):
    skills = db.query(Skill).all()

    return [
        {
            "id": skill.id,
            "name": skill.name,
            "category": skill.category,
            "description": skill.description
        }
        for skill in skills
    ]


@router.get("/{skill_id}")
def get_skill(
    skill_id: int,
    db: Session = Depends(get_db)
):
    skill = (
        db.query(Skill)
        .filter(Skill.id == skill_id)
        .first()
    )

    if not skill:
        raise HTTPException(
            status_code=404,
            detail="Skill not found"
        )

    return {
        "id": skill.id,
        "name": skill.name,
        "category": skill.category,
        "description": skill.description
    }