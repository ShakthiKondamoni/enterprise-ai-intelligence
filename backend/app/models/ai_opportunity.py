from sqlalchemy import Column, ForeignKey,Text,Integer,String,ForeignKey
from sqlalchemy.orm import relationship
from app.database.connection import Base
from sqlalchemy.dialects.postgresql import JSONB

class AIOpportunity(Base):
    __tablename__ = "ai_opportunities"

    id = Column(Integer, primary_key=True, index=True)

    activity_id = Column(Integer, nullable=False)

    description = Column(Text)
    ai_capability = Column(Text)
    automation_potential = Column(String(50))
    human_involvement = Column(Text)
    business_benefit = Column(Text)
    risk = Column(Text)
    role_impact = Column(Text)
    skill_impact = Column(JSONB)