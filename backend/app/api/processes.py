from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.process import Process
from app.schemas.process import ProcessCreate, ProcessResponse


router = APIRouter(
    prefix="/processes",
    tags=["Processes"]
)


@router.post("/", response_model=ProcessResponse)
def create_process(
    process: ProcessCreate,
    db: Session = Depends(get_db)
):
    new_process = Process(
        name=process.name,
        description=process.description,
        business_purpose=process.business_purpose
    )

    db.add(new_process)
    db.commit()
    db.refresh(new_process)

    return new_process


@router.get("/", response_model=list[ProcessResponse])
def get_processes(
    db: Session = Depends(get_db)
):
    return db.query(Process).all()