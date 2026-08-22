from sqlalchemy import Column,Text,Integer,String
from app.database.connection import Base

class Skill(Base):
    __tablename__ = "skills"

    id = Column(Integer,nullable = False,primary_key = True,index = True)
    name = Column(String(255),nullable = False,index = True)
    category = Column(String(100))
    description = Column(Text)