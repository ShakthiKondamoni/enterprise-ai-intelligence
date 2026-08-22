from pydantic import BaseModel


class ActivityCreate(BaseModel):
    process_id: int
    name: str
    description: str | None = None
    sequence: int | None = None


class ActivityResponse(BaseModel):
    id: int
    process_id: int
    name: str
    description: str | None = None
    sequence: int | None = None

    class Config:
        from_attributes = True