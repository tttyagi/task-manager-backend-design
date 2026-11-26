#base.py contains the common foundation for all database models.
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase): #is SQLAlchemy's base class for defining models.
    pass
