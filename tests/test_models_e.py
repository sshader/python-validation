from src.models_e import UserE as User
from tests.fixtures import test_db


"""
SQLModel Mixin, override __init__ to perform validation on model creation only
Fix it so field validators can transform the values
Add a before_insert hook so we at least can't commit invalid data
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
    try:
        user = User(name=123, email="john@example.com")
    except ValueError as e:
        assert "Input should be a valid string" in str(e)
        assert "123" in str(e)
    else:
        assert False, "Should have raised a ValueError"


def test_user_set(test_db):
    user = User(name="John Doe", email="john@example.com")

    # Validation doesn't run on set
    user.name = 123

    # Validation doesn't run on set
    user.name = "John Doe$"

    # ...but at least runs on insert
    test_db.add(user)
    try:
        test_db.commit()
    except ValueError as e:
        assert "Name cannot contain $" in str(e)
    else:
        assert False, "Should have raised a ValueError"

    assert user.name == "John Doe$"


def test_field_validator(test_db):
    try:
        user = User(name="John Doe$", email="john@example.com")
    except ValueError as e:
        assert "Name cannot contain $" in str(e)
    else:
        assert False, "Should have raised a ValueError"


def test_field_validator_transform(test_db):
    user = User(name="John Doe", email="JOHN@example.com")
    assert user.email == "john@example.com"


def test_field_validator_transform_set(test_db):
    user = User(name="John Doe", email="john@example.com")
    user.email = "JOHNDOE@example.com"
    # Validation doesn't run on set
    assert user.email == "JOHNDOE@example.com"
