from src.models_d import UserD as User
from tests.fixtures import test_db


"""
SQLModel Mixin, override __init__ to perform validation on model creation only
Fix it so field validators can transform the values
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

    # !!!! these are still bad
    user.name = 123

    user.name = "John Doe$"

    test_db.add(user)
    test_db.commit()


def test_reading_bad_value(test_db):
    user = User(name="John Doe", email="john@example.com")
    user.name = "John Doe$"
    test_db.add(user)
    test_db.commit()

    # Weirdly enough, this works
    test_db.refresh(user)
    assert user.name == "John Doe$"

    # So does this
    user = test_db.query(User).filter(User.id == user.id).first()
    assert user.name == "John Doe$"

    # This also works
    user = test_db.get(User, user.id)
    assert user.name == "John Doe$"

    # But this doesn't. So seemingly none of the query methods actually call the `__init__` method??
    try:
        user = User(name="John Doe$", email="john@example.com")
    except ValueError as e:
        assert "Name cannot contain $" in str(e)
    else:
        assert False, "Should have raised a ValueError"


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
    # !!!!! this is inconsistent with bare pydantic -- the field validator doesn't
    # run on set
    assert user.email == "JOHNDOE@example.com"
