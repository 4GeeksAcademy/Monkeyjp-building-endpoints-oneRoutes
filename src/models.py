from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import Column, ForeignKey, Table, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship

import enum

db = SQLAlchemy()

# ENUM EXPLICACION


class RazaEnum(enum.Enum):
    HUMANO = 0
    ELFO = 1
    ENANO = 2
    HOBBIT = 3
    ORCO = 4
    MAIA = 5


#SIN EL ENUM    

# class Race(db.Model):
#     __tablename__ = "races"

#     id: Mapped[int] = mapped_column(primary_key=True)
#     name: Mapped[str]

#     characters: Mapped[list["Character"]] = relationship("Character", back_populates="race")

#     def serialize(self):
#         return {
#             "id": self.id,
#             "name": self.name
#         }


favorites_table = Table(
    "favorites",
    db.Model.metadata,
    Column("user_id", ForeignKey("users.id"), primary_key=True),
    Column("character_id", ForeignKey("characters.id"), primary_key=True)
)


class User(db.Model):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str]
    password: Mapped[str]

    favorites: Mapped[list["Character"]] = relationship(
        "Character",
        secondary=favorites_table,
        back_populates="favorited_by"
    )

    def serialize(self):
        return {
            "id": self.id,
            "email": self.email,
            "favorites": [character.serialize() for character in self.favorites]
            # No incluimos password por seguridad

        }


class Character(db.Model):
    __tablename__ = "characters"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    quote: Mapped[str]

    raza: Mapped[RazaEnum] = mapped_column(Enum(RazaEnum), nullable=False)
    #SIN EL ENUM
    # race_id: Mapped[int] = mapped_column(ForeignKey("races.id"), nullable=False)
    # race: Mapped["Race"] = relationship("Race", back_populates="characters")

    favorited_by: Mapped[list["User"]] = relationship(
        "User",
        secondary=favorites_table,
        back_populates="favorites"
    )

    def serialize(self):
        return {
            "id": self.id,
            "name": self.name,
            "quote": self.quote,
            # "favorited_by": [user.id for user in self.favorited_by]
            "raza": self.raza.name
            #SIN EL ENUM
            # "race": self.race.serialize() if self.race else None,
        }
