# -*- coding: utf-8 -*-
"""
Reshapes node parameters for node types whose n8n 2.x schema nests the real
values inside a container object.

n8n 2.x moved the condition of `if` and `filter` into
`parameters.conditions.conditions[0]`, and the rules of `switch` into
`parameters.rules.values[]`. A flat update of `parameters` therefore writes
the new value next to the old structure instead of inside it: the add-on
would report "saved" while n8n kept using the previous value.

Each builder here takes the flat fields the UI collects and returns the
parameters in the shape n8n actually reads.
"""

import json
from typing import Any, Dict, List, Optional


def _first_condition(params: Dict[str, Any]) -> Dict[str, Any]:
    """Return the first condition of a conditions container, creating it."""
    container = params.get("conditions")
    if not isinstance(container, dict):
        container = {}
        params["conditions"] = container

    conditions = container.get("conditions")
    if not isinstance(conditions, list) or not conditions:
        conditions = [{}]
        container["conditions"] = conditions

    condition = conditions[0]
    if not isinstance(condition, dict):
        condition = {}
        conditions[0] = condition

    return condition


def _operator_map(operation: str, current: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    Build the operator object n8n expects: {"type": ..., "operation": ...}.

    The type is kept when the node already has one, otherwise it is derived
    from the operation so n8n does not reject the condition.
    """
    op_type = ""
    single_value = None
    if isinstance(current, dict):
        op_type = str(current.get("type") or "")
        single_value = current.get("singleValue")

    if not op_type:
        op_type = {
            "equals": "string",
            "notEquals": "string",
            "contains": "string",
            "startsWith": "string",
            "endsWith": "string",
            "isEmpty": "boolean",
            "isNotEmpty": "boolean",
            "exists": "boolean",
            "notExists": "boolean",
            "greaterThan": "number",
            "lessThan": "number",
            "gte": "number",
            "lte": "number",
        }.get(operation, "string")

    operator: Dict[str, Any] = {"type": op_type, "operation": operation}
    if single_value is not None:
        operator["singleValue"] = single_value
    return operator


# n8n 2.x only evaluates the condition when the options carry the version
# marker. The value depends on the node's typeVersion:
#   typeVersion 2.4 -> version 4
#   typeVersion 2.3 -> version 3
#   typeVersion 2.2 -> version 2
#   typeVersion 2.1 -> version 1
# The n8n source spells this out in the filter typeOptions of the If node:
#   version: '{{ $nodeVersion >= 2.4 ? 4 : $nodeVersion >= 2.3 ? 3 : ... }}'
# Without the right version the condition is stored but never compared, so
# the `if` always takes the same branch.
_CONDITION_VERSION_BY_NODE_VERSION = {
    2.1: 1,
    2.2: 2,
    2.3: 3,
    2.4: 4,
}


def condition_version_for(node_version: Any) -> int:
    """The `options.version` value n8n expects for a given node typeVersion."""
    try:
        version = float(node_version)
    except (TypeError, ValueError):
        version = 2.4
    if version >= 2.4:
        return 4
    if version >= 2.3:
        return 3
    if version >= 2.2:
        return 2
    return 1


_CONDITION_OPTIONS = {
    "caseSensitive": True,
    "leftValue": "",
    "typeValidation": "strict",
    "version": 4,
}


def _coerce(value: Any, op_type: str) -> Any:
    """n8n wants a real boolean/number when the operator compares one."""
    if op_type == "boolean" and isinstance(value, str):
        low = value.strip().lower()
        if low in ("true", "yes", "1"):
            return True
        if low in ("false", "no", "0"):
            return False
    if op_type == "number" and isinstance(value, str):
        try:
            return int(value)
        except ValueError:
            try:
                return float(value)
            except ValueError:
                return value
    return value


def build_if_params(
    fields: Dict[str, Any],
    existing: Dict[str, Any] | None = None,
    node_version: Any = 2.4,
) -> Dict[str, Any]:
    """
    Parameters for an `if` node in the n8n 2.x shape.

    The value the user typed ends up in
    `parameters.conditions.conditions[0].rightValue`, which is where n8n
    reads it from.
    """
    params: Dict[str, Any] = dict(existing or {})

    container = params.get("conditions")
    if not isinstance(container, dict):
        container = {}
        params["conditions"] = container

    condition = _first_condition(params)

    if "leftValue" in fields:
        condition["leftValue"] = fields["leftValue"]

    if "rightValue" in fields:
        operation = fields.get("operation") or (
            (condition.get("operator") or {}).get("operation")
        )
        operator = _operator_map(str(operation or "equals"), condition.get("operator"))
        condition["operator"] = operator
        condition["rightValue"] = _coerce(fields["rightValue"], operator["type"])

    if "operation" in fields:
        operator = _operator_map(fields["operation"], condition.get("operator"))
        condition["operator"] = operator
        if "rightValue" in condition:
            condition["rightValue"] = _coerce(condition["rightValue"], operator["type"])

    container.setdefault("options", dict(_CONDITION_OPTIONS))
    container.setdefault("combinator", "and")

    # The version marker in the options is what makes n8n evaluate the
    # condition at all.
    options = container.get("options")
    if not isinstance(options, dict):
        options = dict(_CONDITION_OPTIONS)
        container["options"] = options
    options["version"] = condition_version_for(node_version)
    options.setdefault("typeValidation", _CONDITION_OPTIONS["typeValidation"])
    options.setdefault("caseSensitive", _CONDITION_OPTIONS["caseSensitive"])
    options.setdefault("leftValue", _CONDITION_OPTIONS["leftValue"])

    params.setdefault("looseTypeValidation", False)
    params.setdefault("options", {})

    return params


def build_filter_params(
    fields: Dict[str, Any],
    existing: Dict[str, Any] | None = None,
    node_version: Any = 2.4,
) -> Dict[str, Any]:
    """
    Parameters for a `filter` node in the n8n 2.x shape.
    """
    params: Dict[str, Any] = dict(existing or {})

    container = params.get("conditions")
    if not isinstance(container, dict):
        container = {}
        params["conditions"] = container

    condition = _first_condition(params)

    if "leftValue" in fields:
        condition["leftValue"] = fields["leftValue"]

    if "rightValue" in fields:
        operator = condition.get("operator") or {"type": "boolean", "operation": "equals"}
        condition["operator"] = operator
        condition["rightValue"] = _coerce(fields["rightValue"], operator.get("type", "boolean"))

    options = container.get("options")
    if not isinstance(options, dict):
        options = dict(_CONDITION_OPTIONS)
        container["options"] = options
    options["version"] = condition_version_for(node_version)
    options.setdefault("typeValidation", _CONDITION_OPTIONS["typeValidation"])

    return params


def build_switch_params(fields: Dict[str, Any], existing: Dict[str, Any] | None = None) -> Dict[str, Any]:
    """
    Parameters for a `switch` node in the n8n 2.x shape.

    `rules` is a JSON string in the UI, so it is parsed and stored as the
    object n8n expects.
    """
    params: Dict[str, Any] = dict(existing or {})

    if "mode" in fields:
        params["mode"] = fields["mode"]

    if "numberOutputs" in fields:
        try:
            params["numberOutputs"] = int(float(fields["numberOutputs"]))
        except (TypeError, ValueError):
            params["numberOutputs"] = fields["numberOutputs"]

    if "rules" in fields:
        raw = fields["rules"]
        if isinstance(raw, str):
            try:
                params["rules"] = json.loads(raw) if raw.strip() else {"values": []}
            except json.JSONDecodeError:
                # Keep the text so the user can see and fix it; n8n will
                # report the invalid value itself.
                params["rules"] = raw
        else:
            params["rules"] = raw

    return params


def build_set_params(fields: Dict[str, Any], existing: Dict[str, Any] | None = None) -> Dict[str, Any]:
    """
    Parameters for a `set` node in the n8n 2.x shape.

    n8n 3.x expects `assignments.assignments[]`; the old flat
    `values` key is what breaks it.
    """
    params: Dict[str, Any] = dict(existing or {})

    raw = fields.get("assignments")
    if raw is None:
        raw = fields.get("values")

    if raw is None:
        return params

    assignments: List[Dict[str, Any]] = []

    if isinstance(raw, str):
        try:
            parsed = json.loads(raw)
            raw = parsed
        except json.JSONDecodeError:
            return params

    if isinstance(raw, dict):
        raw = raw.get("assignments") or raw.get("values") or []

    if isinstance(raw, list):
        for item in raw:
            if isinstance(item, dict):
                assignments.append(item)
            elif isinstance(item, str):
                assignments.append({"name": item, "value": "", "type": "string"})

    params["assignments"] = {"assignments": assignments}
    # The old key confuses n8n when both are present.
    params.pop("values", None)

    return params


def build_code_params(fields: Dict[str, Any], existing: Dict[str, Any] | None = None) -> Dict[str, Any]:
    """
    Parameters for a `code` node in the n8n 2.x shape.

    n8n reads the script from `jsCode` or from `pythonCode`, depending on
    the language. The add-on collects a single "Source Code" field, so
    without this the script is written to `parameters.code`, which n8n
    ignores and the node runs empty.
    """
    params: Dict[str, Any] = dict(existing or {})

    source = fields.get("code")
    if source is None:
        source = fields.get("jsCode")
    if source is None:
        source = fields.get("pythonCode")

    if source is None:
        return params

    language = fields.get("language") or params.get("language") or "javaScript"
    is_python = str(language).lower() in ("python", "py", "python3")

    if is_python:
        params["language"] = "python"
        params["pythonCode"] = source
        params.pop("jsCode", None)
    else:
        params["language"] = "javaScript"
        params["jsCode"] = source
        params.pop("pythonCode", None)

    # The flat key confuses n8n when both are present.
    params.pop("code", None)

    return params


NODE_BUILDERS = {
    "n8n-nodes-base.if": build_if_params,
    "n8n-nodes-base.filter": build_filter_params,
    "n8n-nodes-base.switch": build_switch_params,
    "n8n-nodes-base.set": build_set_params,
    "n8n-nodes-base.code": build_code_params,
}


def build_nested_parameters(
    node_type: str,
    fields: Dict[str, Any],
    existing: Dict[str, Any] | None = None,
    node_version: Any = 2.4,
) -> Dict[str, Any]:
    """
    Apply the nested builder of `node_type`, if it has one. Node types
    without one keep their parameters untouched.
    """
    builder = NODE_BUILDERS.get(node_type)
    if builder is None:
        return dict(existing or {})
    if builder in (build_if_params, build_filter_params):
        return builder(fields, existing, node_version)
    return builder(fields, existing)
