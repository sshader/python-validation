from re import A
from typing import TypeVar

from sqlalchemy import event
from sqlmodel import SQLModel


T = TypeVar("T")

"""
In the actual code, this creates two classes that are interconnected that share functionality
via the mixin. For the purposes of this example, we're creating a single class.
"""


class OtherMixin(SQLModel):
    def other_mixin_method(self):
        print("other mixin method")


def create_from_mixin_b(
    mixin_cls: T,
    cls_base_name: str,
    table_name: str,
    table_args: tuple = (),
) -> T:
    class_name = cls_base_name

    class_dict = {
        "__tablename__": table_name,
        "__table_args__": table_args,
    }
    current_cls = type(class_name, (mixin_cls, OtherMixin), class_dict, table=True)

    return current_cls


def create_from_mixin_c(
    mixin_cls: T,
    cls_base_name: str,
    table_name: str,
    table_args: tuple = (),
) -> T:
    class_name = cls_base_name

    class_dict = {
        "__tablename__": table_name,
        "__table_args__": table_args,
    }
    current_cls = type(class_name, (mixin_cls, OtherMixin), class_dict, table=True)
    pydantic_validator = getattr(mixin_cls, "__pydantic_validator__", {})
    # Override the __init__ method to validate the data
    old_init = current_cls.__init__

    def new_init(self, *args, **kwargs):
        pydantic_validator.validate_python(kwargs, self_instance=self)
        old_init(self, *args, **kwargs)

    current_cls.__init__ = new_init

    return current_cls


def create_from_mixin_d(
    mixin_cls: T,
    cls_base_name: str,
    table_name: str,
    table_args: tuple = (),
) -> T:
    class_name = cls_base_name

    class_dict = {
        "__tablename__": table_name,
        "__table_args__": table_args,
    }
    current_cls = type(class_name, (mixin_cls, OtherMixin), class_dict, table=True)
    pydantic_validator = getattr(mixin_cls, "__pydantic_validator__", {})
    # Override the __init__ method to validate the data
    old_init = current_cls.__init__

    def new_init(self, *args, **kwargs):
        old_init(self, *args, **kwargs)
        # Apparently _sa_instance_state gets cleared by the validator
        # and then causes sqlalchemy to be sad, so copying it over manually
        _sa_instance_state = getattr(self, "_sa_instance_state", None)
        pydantic_validator.validate_python(kwargs, self_instance=self)
        self._sa_instance_state = _sa_instance_state

    current_cls.__init__ = new_init

    return current_cls


def create_from_mixin_e(
    mixin_cls: T,
    cls_base_name: str,
    table_name: str,
    table_args: tuple = (),
) -> T:
    class_name = cls_base_name

    class_dict = {
        "__tablename__": table_name,
        "__table_args__": table_args,
    }
    current_cls = type(class_name, (mixin_cls, OtherMixin), class_dict, table=True)
    pydantic_validator = getattr(mixin_cls, "__pydantic_validator__", {})
    # Override the __init__ method to validate the data
    old_init = current_cls.__init__

    def new_init(self, *args, **kwargs):
        old_init(self, *args, **kwargs)
        # Apparently _sa_instance_state gets cleared by the validator
        # and then causes sqlalchemy to be sad, so copying it over manually
        _sa_instance_state = getattr(self, "_sa_instance_state", None)
        pydantic_validator.validate_python(kwargs, self_instance=self)
        self._sa_instance_state = _sa_instance_state

    current_cls.__init__ = new_init

    # Add a listener on the before_insert event to validate the data
    def before_insert(mapper, connection, target):
        # Apparently we need the same _sa_instance_state hack again
        _sa_instance_state = getattr(target, "_sa_instance_state", None)
        pydantic_validator.validate_python(target.__dict__, self_instance=target)
        target._sa_instance_state = _sa_instance_state

    event.listen(current_cls, "before_insert", before_insert)

    return current_cls


def create_from_mixin_h(
    mixin_cls: T,
    cls_base_name: str,
    table_name: str,
    table_args: tuple = (),
) -> T:
    class_name = cls_base_name

    class_dict = {
        "__tablename__": table_name,
        "__table_args__": table_args,
    }
    current_cls = type(class_name, (mixin_cls, OtherMixin), class_dict, table=True)
    pydantic_serializer = getattr(mixin_cls, "__pydantic_serializer__", {})
    setattr(current_cls, "__pydantic_serializer__", pydantic_serializer)

    pydantic_validator = getattr(mixin_cls, "__pydantic_validator__", {})
    # Override the __init__ method to validate the data
    old_init = current_cls.__init__

    def new_init(self, *args, **kwargs):
        old_init(self, *args, **kwargs)
        # Apparently _sa_instance_state gets cleared by the validator
        # and then causes sqlalchemy to be sad, so copying it over manually
        _sa_instance_state = getattr(self, "_sa_instance_state", None)
        pydantic_validator.validate_python(kwargs, self_instance=self)
        self._sa_instance_state = _sa_instance_state

    current_cls.__init__ = new_init

    # Add a listener on the before_insert event to validate the data
    def before_insert(mapper, connection, target):
        # Apparently we need the same _sa_instance_state hack again
        _sa_instance_state = getattr(target, "_sa_instance_state", None)
        pydantic_validator.validate_python(target.__dict__, self_instance=target)
        target._sa_instance_state = _sa_instance_state

    event.listen(current_cls, "before_insert", before_insert)

    return current_cls
