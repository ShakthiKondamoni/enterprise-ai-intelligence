from pydantic import BaseModel


class ProcessCreate(BaseModel):
    name: str
    description: str | None = None
    business_purpose: str | None = None


class ProcessResponse(ProcessCreate):
    id: int

    class Config:
        from_attributes = True