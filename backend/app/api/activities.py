from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.activity import Activity
from app.models.process import Process
from app.models.role import Role
from app.models.relationships import activity_roles


router = APIRouter(
    prefix="/activities",
    tags=["Activities"]
)


@router.post("/")
def create_activity(
    process_id: int,
    name: str,
    description: str | None = None,
    sequence: int | None = None,
    db: Session = Depends(get_db)
):
    process = (
        db.query(Process)
        .filter(Process.id == process_id)
        .first()
    )

    if not process:
        raise HTTPException(
            status_code=404,
            detail="Process not found"
        )

    activity = Activity(
        process_id=process_id,
        name=name,
        description=description,
        sequence=sequence
    )

    db.add(activity)
    db.commit()
    db.refresh(activity)

    return activity


@router.get("/{process_id}")
def get_activities(
    process_id: int,
    db: Session = Depends(get_db)
):
    activities = (
        db.query(Activity)
        .filter(Activity.process_id == process_id)
        .order_by(Activity.sequence)
        .all()
    )

    return activities


@router.post("/{activity_id}/roles/{role_id}")
def assign_role_to_activity(
    activity_id: int,
    role_id: int,
    db: Session = Depends(get_db)
):
    # Check activity
    activity = (
        db.query(Activity)
        .filter(Activity.id == activity_id)
        .first()
    )

    if not activity:
        raise HTTPException(
            status_code=404,
            detail="Activity not found"
        )

    # Check role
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

    # Check whether relationship already exists
    existing = (
        db.query(activity_roles)
        .filter(
            activity_roles.c.activity_id == activity_id,
            activity_roles.c.role_id == role_id
        )
        .first()
    )

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Role already assigned to activity"
        )

    # Create relationship
    db.execute(
        activity_roles.insert().values(
            activity_id=activity_id,
            role_id=role_id
        )
    )

    db.commit()

    return {
        "message": "Role assigned to activity successfully",
        "activity_id": activity_id,
        "role_id": role_id,
        "role_name": role.name
    }


@router.get("/{activity_id}/roles")
def get_activity_roles(
    activity_id: int,
    db: Session = Depends(get_db)
):
    activity = (
        db.query(Activity)
        .filter(Activity.id == activity_id)
        .first()
    )

    if not activity:
        raise HTTPException(
            status_code=404,
            detail="Activity not found"
        )

    roles = (
        db.query(Role)
        .join(
            activity_roles,
            Role.id == activity_roles.c.role_id
        )
        .filter(
            activity_roles.c.activity_id == activity_id
        )
        .all()
    )

    return roles