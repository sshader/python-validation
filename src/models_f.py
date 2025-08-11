from pydantic import ConfigDict, field_validator

# Same mixin as E, but with `validate_assignment=True`
from src.create_from_mixin import create_from_mixin_e as create_from_mixin
from sqlmodel import SQLModel, Field
import uuid
import sqlmodel


class UserFMixin(SQLModel):
    model_config = ConfigDict(validate_assignment=True)
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    name: str = Field(nullable=False, sa_type=sqlmodel.String)
    email: str = Field(default="", unique=True, nullable=False)
    settings: dict = Field(default_factory=dict, sa_type=sqlmodel.JSON)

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

    @field_validator("settings")
    def validate_settings(cls, v):
        if not isinstance(v, dict):
            raise ValueError("Settings must be a dictionary")
        if "should_not_validate" in v:
            raise ValueError("Settings cannot contain 'should_not_validate'")
        return v


class UserF(
    UserFMixin,
): ...


UserF = create_from_mixin(
    mixin_cls=UserFMixin,
    cls_base_name="UserFMixin",
    table_name="users_f",
)
