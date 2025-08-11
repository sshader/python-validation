from src.models_g import Settings, UserG as User
from tests.fixtures import test_db


"""
SQLModel Mixin, override __init__ to perform validation on model creation only
Fix it so field validators can transform the values
Use `validate_assignment` to perform validation on assignment which catches most errors before even committing

Use a pydantic model for Settings + field validator. Now we basically can't write to the DB without
hitting JSON serialization errors (but pydantic is happy)
"""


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
        assert "Extra inputs are not permitted" in str(e)
        assert "should_not_validate" in str(e)
    else:
        assert False, "Should have raised a ValueError"

    user = User(
        name="John Doe",
        email="john@example.com",
    )

    assert isinstance(user.settings, Settings)
    user.settings.timezone = "Europe/London"

    # !!!!! This fails because the field serializer doesn't get called
    test_db.add(user)
    try:
        test_db.commit()
    except Exception as e:
        assert "Object of type Settings is not JSON serializable" in str(e)
    else:
        assert False, "Should have raised a ValueError"
