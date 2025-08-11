import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.models_b import UserB as User
from sqlmodel import SQLModel
from tests.fixtures import test_db


"""
Status quo -- the pydantic types are basically just a suggestion
"""


def test_user_creation(test_db):
    user = User(name="John Doe", email="john@example.com")

    test_db.add(user)
    test_db.commit()
    test_db.refresh(user)

    assert user.id is not None
    assert user.name == "John Doe"
    assert user.email == "john@example.com"


def test_user_creation_validation(test_db):
    # !!!!! no field validation
    user = User(name=123, email="john@example.com")


def test_user_set(test_db):
    user = User(name="John Doe", email="john@example.com")

    # !!!!! no field validation
    user.name = 123


def test_field_validator(test_db):
    # !!!!! field_validator just doesn't work here
    user = User(name="John Doe$", email="john@example.com")


def test_field_validator_transform(test_db):
    user = User(name="John Doe", email="JOHN@example.com")
    # !!!!! this is also inconsistent with bare pydantic -- the field validator
    # should be lower casing this
    assert user.email == "JOHN@example.com"


def test_field_validator_transform_set(test_db):
    user = User(name="John Doe", email="john@example.com")
    user.email = "JOHNDOE@example.com"
    # !!!!! this is also inconsistent with bare pydantic -- the field validator
    # should be lower casing this
    assert user.email == "JOHNDOE@example.com"
