from pydantic import BaseModel


class SkillCreate(BaseModel):
    name: str
    category: str | None = None
    description: str | None = None


class SkillResponse(BaseModel):
    id: int
    name: str
    category: str | None = None
    description: str | None = None

    class Config:
        from_attributes = True