from pydantic import ConfigDict, field_validator
from src.create_from_mixin import create_from_mixin_e as create_from_mixin
from sqlmodel import SQLModel, Field
import uuid
import sqlmodel


class UserEMixin(SQLModel):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    name: str = Field(nullable=False, sa_type=sqlmodel.String)
    email: str = Field(default="", unique=True, nullable=False)

    @field_validator("name")
    def validate_name(cls, v):
        if "$" in v:
            raise ValueError("Name cannot contain $")
        return v

    @field_validator("email")
    def validate_email(cls, v):
        """
        This is actually a bad example because technically emails are case sensitive, but whatever
        """
        return v.lower()


class UserE(
    UserEMixin,
): ...


UserE = create_from_mixin(
    mixin_cls=UserEMixin,
    cls_base_name="UserE",
    table_name="users_e",
)
