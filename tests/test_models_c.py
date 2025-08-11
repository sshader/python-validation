from src.models_c import UserC as User
from tests.fixtures import test_db


"""
SQLModel Mixin, override __init__ to perform validation on model creation only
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

    # !!!!! Validation not running on set
    user.name = 123
    # In the case above, the DB should catch it

    # But this would fail validation and can be saved to the DB
    user.name = "John Doe$"
    test_db.add(user)
    test_db.commit()


def test_field_validator(test_db):
    try:
        user = User(name="John Doe$", email="john@example.com")
    except ValueError as e:
        assert "Name cannot contain $" in str(e)
    else:
        assert False, "Should have raised a ValueError"


def test_field_validator_transform(test_db):
    user = User(name="John Doe", email="JOHN@example.com")
    # !!!!! this is inconsistent with bare pydantic -- the field validator
    assert user.email == "JOHN@example.com"


def test_field_validator_transform_set(test_db):
    user = User(name="John Doe", email="john@example.com")
    user.email = "JOHNDOE@example.com"
    # !!!!! this is also inconsistent with bare pydantic -- the field validator
    # should be lower casing this
    assert user.email == "JOHNDOE@example.com"
