from sqlalchemy import Column, ForeignKey, Integer, String, Text
from app.database.connection import Base


class Activity(Base):
    __tablename__ = "activities"

    id = Column(Integer, primary_key=True, index=True)

    process_id = Column(
        Integer,
        ForeignKey("processes.id"),
        nullable=False,
        index=True
    )

    name = Column(String(255), nullable=False)

    description = Column(Text)

    sequence = Column(Integer)