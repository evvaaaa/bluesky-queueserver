from bluesky.utils import MsgGenerator
from dataclasses import dataclass
from enum import Enum
import typing
import inspect
from types import GenericAlias


@dataclass(frozen=True)
class AnnotationInfo:
    devices: dict[type, tuple[str, ...]] | None = None
    plans: dict[MsgGenerator, tuple[str, ...]] | None = None
    min: float | None = None
    max: float | None = None
    step: float | None = None
    convert_plan_names: bool | None = None
    convert_device_names: bool | None = None

    def to_schema(self) -> dict:
        parameter_info = {}
        for name, value in (
            ("max", self.max),
            ("min", self.min),
            ("step", self.step),
            ("convert_plan_names", self.convert_plan_names or self.plans is not None),
            (
                "convert_device_names",
                self.convert_device_names or self.devices is not None,
            ),
        ):
            if value is not None:
                parameter_info[name] = value

        for name, value in ("plans", self.plans), ("devices", self.devices):
            if value is not None:
                parameter_info[name] = {
                    o.__name__: allowed  # type: ignore
                    for o, allowed in value.items()
                }
        return parameter_info


def type_annotation_to_schema(annotation: typing.Any) -> dict:
    name = (
        repr(annotation).strip("'")
        if not hasattr(annotation, "__name__") or isinstance(annotation, GenericAlias)
        else annotation.__name__
    )
    if isinstance(annotation, type) and issubclass(annotation, Enum):
        return {
            "annotation": name,
            "enums": {name: [e.value for e in annotation]},
        }
    return {"annotation": name}


def parse_annotations(func):
    """
    Parse the annotation info string and return a dictionary with the parsed information.

    The annotation info string is expected to be in the format:
    "key1=value1;key2=value2;..."

    Parameters
    ----------
    func: Callable or Plan
        The method to parse parameter annotations from.

    Returns
    -------
    dict
        A dictionary containing the parsed annotation information.
    """
    sig = inspect.signature(func)
    parameters = {}
    for name, param in sig.parameters.items():
        parameters[name] = {}
        if typing.get_origin(param.annotation) is typing.Annotated:
            for arg in typing.get_args(param.annotation):
                if isinstance(arg, AnnotationInfo):
                    parameters[name].update(arg.to_schema())
                else:
                    parameters[name].update(type_annotation_to_schema(arg))
        else:
            parameters[name].update(type_annotation_to_schema(param.annotation))

        if param.default is not inspect.Parameter.empty:
            parameters[name]["default"] = param.default
    return parameters
