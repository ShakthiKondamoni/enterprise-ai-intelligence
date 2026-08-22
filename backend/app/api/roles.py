from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.role import Role

from app.schemas.role import RoleCreate, RoleResponse

from app.models.skill import Skill
from app.models.relationships import role_skills
from app.schemas.skill import SkillResponse


router = APIRouter(
    prefix="/roles",tags=["Roles"])

@router.post("/", response_model=RoleResponse)
def create_role(data: RoleCreate, db: Session = Depends(get_db)):
    existing_role = db.query(Role).filter(Role.name == data.name).first()

    if existing_role:
        raise HTTPException(
            status_code=400, detail="Role already exists"
            )

    role = Role(
        name=data.name,
        description=data.description
    )

    db.add(role)
    db.commit()
    db.refresh(role)

    return role


@router.get("/", response_model=list[RoleResponse])
def get_roles(
    db: Session = Depends(get_db)
):
    return db.query(Role).all()

@router.get("/{role_id}", response_model=RoleResponse)
def get_role(
    role_id: int,
    db: Session = Depends(get_db)
):
    role = db.query(Role).filter(Role.id == role_id).first()

    if not role:
        raise HTTPException(status_code=404, detail="Role not found")
    
    return {
        "id": role.id,
        "name": role.name,
        "description": role.description
    }


@router.get("/{role_id}/skills/{skill_id}", response_model=SkillResponse)
def assign_skill_to_role(
     role_id: int,
    skill_id: int,
    db: Session = Depends(get_db)
):

    role = db.query(Role).filter(Role.id == role_id).first()

    if not role:
        raise HTTPException(status_code=404, detail="Role not found")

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

    existing = db.execute(
        role_skills.select().where(
            role_skills.c.role_id == role_id,
            role_skills.c.skill_id == skill_id
        )
    ).first()

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Skill already assigned to this role"
        )

    db.execute(
        role_skills.insert().values(
            role_id=role_id,
            skill_id=skill_id
        )
    )

    db.commit()

    return {
        "message": "Skill assigned to role",
        "role_id": role_id,
        "skill_id": skill_id,
        "skill_name": skill.name
    }


@router.get("/{role_id}/skills")
def get_role_skills(
    role_id: int,
    db: Session = Depends(get_db)
):
    role = (
        db.query(Role)
        .filter(Role.id == role_id)
        .first()
    )

    if not role:
        raise HTTPException(
            status_code=404,
            detail="Role not found"
        )

    skills = (
        db.query(Skill)
        .join(
            role_skills,
            Skill.id == role_skills.c.skill_id
        )
        .filter(
            role_skills.c.role_id == role_id
        )
        .order_by(Skill.id)
        .all()
    )

    return [
        {
            "id": skill.id,
            "name": skill.name,
            "category": skill.category,
            "description": skill.description
        }
        for skill in skills
    ]