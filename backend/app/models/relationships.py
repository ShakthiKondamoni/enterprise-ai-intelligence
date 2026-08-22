from sqlalchemy import Column, ForeignKey, Integer, Table

from app.database.connection import Base


activity_roles = Table(
    "activity_roles",
    Base.metadata,

    Column(
        "activity_id",
        Integer,
        ForeignKey("activities.id"),
        primary_key=True
    ),

    Column(
        "role_id",
        Integer,
        ForeignKey("roles.id"),
        primary_key=True
    )
)


role_skills = Table(
    "role_skills",
    Base.metadata,

    Column(
        "role_id",
        Integer,
        ForeignKey("roles.id"),
        primary_key=True
    ),

    Column(
        "skill_id",
        Integer,
        ForeignKey("skills.id"),
        primary_key=True
    )
)