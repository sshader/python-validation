from src.models_h import Settings, UserH as User
from tests.fixtures import test_db_with_custom_serializer as test_db


"""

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

    test_db.add(user)
    test_db.commit()
    test_db.refresh(user)
    # !!!! again, somehow the __init__ does not get called when reading from the db,
    # so this is a dict instead of a Settings object
    assert isinstance(user.settings, Settings) is False
