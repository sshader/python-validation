import uuid
from sqlmodel import text
from src.models_a import Settings, UserA as User
from tests.fixtures import test_db, test_db_with_custom_serializer


"""
Plain SQLModel

Things that are less than ideal:
- We need a custom serializer to deal with the pydantic models for fields
- The SQL read path doesn't go through the field validators
    - Maybe https://github.com/fastapi/sqlmodel/issues/453 is related -- it sounds like SQLModels in general don't
    support validation on instantiation as a "feature" to work around circular database relationships 
    (https://github.com/fastapi/sqlmodel/issues/52#issuecomment-1311987732)
    - I'm a little surprised that the first test passes in this case, but I think it comes from the `validate_assignment`
    flag being set to True on the model.
"""


def test_user_creation_validation(test_db):
    # This is working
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


def test_reading_values_from_db(test_db_with_custom_serializer):
    """Test using raw SQL with proper UUID handling"""
    user = User(
        name="John Doe",
        email="john@example.com",
    )
    test_db_with_custom_serializer.add(user)
    test_db_with_custom_serializer.commit()

    result = test_db_with_custom_serializer.execute(
        text("UPDATE users_a SET name = :name, email = :email WHERE id = :id"),
        {
            "id": user.id.hex,
            "name": "Jane Doe$",
            "email": "JANE@example.com",
        },
    )
    assert result.rowcount == 1
    test_db_with_custom_serializer.commit()

    user = test_db_with_custom_serializer.query(User).filter(User.id == user.id).first()
    # !!!! These don't go through the field validators
    assert user.name == "Jane Doe$"
    assert user.email == "JANE@example.com"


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
    try:
        test_db.commit()
    except Exception as e:
        assert "Object of type Settings is not JSON serializable" in str(e)
    else:
        assert False, "Should have raised a ValueError"


def test_field_validator_nested_dict_with_custom_serializer(
    test_db_with_custom_serializer,
):
    user = User(
        name="John Doe",
        email="john@example.com",
    )
    user.settings.timezone = "Europe/London"

    test_db_with_custom_serializer.add(user)
    test_db_with_custom_serializer.commit()
    test_db_with_custom_serializer.refresh(user)

    # !!!! somehow the field validator isn't getting called when reading from the db
    assert isinstance(user.settings, Settings) is False
