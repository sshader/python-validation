from src.models_f import UserF as User
from tests.fixtures import test_db


"""
SQLModel Mixin, override __init__ to perform validation on model creation only
Fix it so field validators can transform the values
Use `validate_assignment` to perform validation on assignment which catches most errors before even committing

This is v close to what I actually want. There's a little weirdness around things that are internally mutable
(like dicts) that can bypass the assignment validation.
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

    try:
        user.name = 123
    except ValueError as e:
        assert "Input should be a valid string" in str(e)
        assert "123" in str(e)
    else:
        assert False, "Should have raised a ValueError"

    try:
        user.name = "John Doe$"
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
    assert user.email == "johndoe@example.com"


def test_field_validator_nested_dict(test_db):
    user = User(
        name="John Doe",
        email="john@example.com",
    )
    try:
        user.settings = {"should_not_validate": "test"}
    except ValueError as e:
        assert "Settings cannot contain 'should_not_validate'" in str(e)
    else:
        assert False, "Should have raised a ValueError"

    # !!!! This passes since it's not actually an assignment to the pydantic model
    user.settings["should_not_validate"] = "test"

    test_db.add(user)
    try:
        # But at least this fails from the before_insert hook
        test_db.commit()
    except ValueError as e:
        assert "Settings cannot contain 'should_not_validate'" in str(e)
    else:
        assert False, "Should have raised a ValueError"
