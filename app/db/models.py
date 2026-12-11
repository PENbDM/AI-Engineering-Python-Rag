from sqlalchemy.orm import DeclarativeBase, mapped_column,Mapped
from pgvector.sqlalchemy import Vector
from sqlalchemy import Text
from app.config import settings

class Base(DeclarativeBase):
    pass


class Chunk(Base):
    __tablename__="chunks"

    id: Mapped[int] = mapped_column(primary_key=True)
    content: Mapped[str] = mapped_column(Text)
    embedding: Mapped[list[float]] = mapped_column(
        Vector(settings.embedding_dimension)
    )