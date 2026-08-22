from sqlalchemy import Column, Integer, String, Text

from app.database.connection import Base

class Process(Base):
    __tablename__ = "processes"

    id = Column(Integer,primary_key = True,index = True)
    name = Column(String,nullable = False,index = True)

    description = Column(Text)

    business_purpose = Column(Text)