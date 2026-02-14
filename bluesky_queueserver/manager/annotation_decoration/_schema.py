"""Contains annotation schema. This is used no matter how details of a plan are parsed."""

import jsonschema

PARAMETER_ANNOTATION_SCHEMA = {
    "type": "object",
    "properties": {
        "description": {"type": "string"},
        "parameters": {
            "type": "object",
            "additionalProperties": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "description": {"type": "string"},
                    "annotation": {"type": "string"},
                    "devices": {
                        "$ref": "#/definitions/custom_types_plans_devices",
                    },
                    "plans": {
                        "$ref": "#/definitions/custom_types_plans_devices",
                    },
                    "enums": {
                        "$ref": "#/definitions/custom_types",
                    },
                    "default": {},  # Expression of any time should be accepted
                    "min": {"type": "number"},
                    "max": {"type": "number"},
                    "step": {"type": "number"},
                    "convert_plan_names": {"type": "boolean"},
                    "convert_device_names": {"type": "boolean"},
                },
            },
        },
    },
    "additionalProperties": False,
    "definitions": {
        "custom_types": {
            "type": "object",
            "additionalProperties": False,
            "patternProperties": {
                "^[_a-zA-Z][_a-zA-Z0-9]*$": {
                    "type": "array",
                    "items": {"type": "string"},
                },
            },
        },
        "custom_types_plans_devices": {
            "type": "object",
            "additionalProperties": False,
            "patternProperties": {
                "^[_a-zA-Z][_a-zA-Z0-9]*$": {
                    "anyOf": [
                        {
                            "type": "array",
                            "items": {"type": "string"},
                        },
                    ],
                },
            },
        },
    },
}


# Create custom validator which recognizes lists and tuples as jsonschema 'arrays'
def _is_array(checker, instance):
    return isinstance(instance, (list, tuple))


type_checker = jsonschema.Draft3Validator.TYPE_CHECKER.redefine("array", _is_array)
ValidatorCustom = jsonschema.validators.extend(
    jsonschema.Draft7Validator, type_checker=type_checker
)
PARAMETER_ANNOTATION_VALIDATOR = ValidatorCustom(schema=PARAMETER_ANNOTATION_SCHEMA)
