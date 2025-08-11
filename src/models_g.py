from enum import StrEnum
from pydantic import BaseModel, ConfigDict, field_serializer, field_validator

# Same mixin as E, but with `validate_assignment=True`
from src.create_from_mixin import create_from_mixin_e as create_from_mixin
from sqlmodel import SQLModel, Field
import uuid
import sqlmodel


class DisplayPreferences(StrEnum):
    DARK = "dark"
    LIGHT = "light"
    SYSTEM = "system"


class Settings(BaseModel):
    model_config = ConfigDict(extra="forbid")
    timezone: str = Field(default="UTC")
    notifications_enabled: bool = Field(default=False)
    display_preferences: DisplayPreferences = Field(default=DisplayPreferences.SYSTEM)


class UserGMixin(SQLModel):
    model_config = ConfigDict(validate_assignment=True)
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    name: str = Field(nullable=False, sa_type=sqlmodel.String)
    email: str = Field(default="", unique=True, nullable=False)
    settings: Settings = Field(default_factory=Settings, sa_type=sqlmodel.JSON)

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
        if isinstance(v, Settings):
            return v
        elif isinstance(v, dict):
            return Settings(**v)
        else:
            raise ValueError("Settings must be a dictionary or a Settings object")

    @field_serializer("settings")
    def serialize_settings(self, v, _info):
        return v.model_dump_json()


class UserG(
    UserGMixin,
): ...


UserG = create_from_mixin(
    mixin_cls=UserGMixin,
    cls_base_name="UserGMixin",
    table_name="users_g",
)
