from sqlalchemy import Column,Text,Integer,String
from app.database.connection import Base

class Role(Base):
    __tablename__ = "roles"

    id = Column(Integer,primary_key = True,index = True)
    name = Column(String(255),nullable = False,index = True)
    description = Column(Text)  