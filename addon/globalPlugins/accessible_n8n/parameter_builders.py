# -*- coding: utf-8 -*-
"""
Builds node parameters for node types whose n8n 2.x schema is not a flat
key/value map.

n8n 2.x moved the schedule trigger to a nested `rule` object and ignores the
old flat `interval_type` / `interval_value` keys. A workflow saved with the
old keys looks configured but never fires on time, because n8n reads
`rule.interval[0].field` and falls back to the default (every hour).
"""

from typing import Any, Dict

import json

INTERVAL_FIELDS = {
    "hours": "hoursInterval",
    "minutes": "minutesInterval",
    "days": "daysInterval",
    "weeks": "weeksInterval",
    "months": "monthsInterval",
}


def build_schedule_trigger_params(
    interval_type: str = "hours",
    interval_value: Any = 1,
    existing: Dict[str, Any] | None = None,
) -> Dict[str, Any]:
    """
    Return the parameters for a schedule trigger node in the format n8n 2.x
    actually reads. Keeps any other parameter the node already had.
    """
    params: Dict[str, Any] = dict(existing or {})

    # Drop the flat legacy keys: n8n 2.x ignores them and they only confuse
    # whoever reads the workflow later.
    params.pop("interval_type", None)
    params.pop("interval_value", None)

    interval_type = (interval_type or "hours").strip()
    value = str(interval_value).strip() if interval_value not in (None, "") else "1"

    if interval_type == "cronExpression":
        params["rule"] = {"interval": [{"field": "cronExpression", "expression": value}]}
        return params

    key = INTERVAL_FIELDS.get(interval_type)
    if key is None:
        # Unknown type: keep whatever was there and do not invent one.
        params.setdefault("rule", {"interval": [{"field": "hours", "hoursInterval": 1}]})
        return params

    try:
        number = max(1, int(float(value)))
    except (TypeError, ValueError):
        # The value is not a number. Keeping it lets n8n report the
        # problem instead of the schedule silently going back to the
        # default and the user never knowing why.
        params["rule"] = {"interval": [{"field": interval_type, key: value}]}
        return params

    params["rule"] = {"interval": [{"field": interval_type, key: number}]}
    return params


def build_parameters(node_type: str, fields: Dict[str, Any], existing: Dict[str, Any] | None = None) -> Dict[str, Any]:
    """
    Apply the parameter builder for `node_type`, if it has one. Other node
    types keep the plain field values.
    """
    if node_type == "n8n-nodes-base.scheduleTrigger":
        return build_schedule_trigger_params(
            interval_type=fields.get("interval_type", "hours"),
            interval_value=fields.get("interval_value", 1),
            existing=existing,
        )
    return dict(existing or {})


def normalize_workflow_parameters(nodes: Any) -> int:
    """
    Fix the parameters of every node in a workflow in place and return how
    many nodes were changed.

    This runs on every save, so a workflow that was created with the old
    flat `interval_type` / `interval_value` keys gets the `rule` n8n 2.x
    actually reads, instead of silently firing on the default schedule.

    The same happens for the condition nodes: when the add-on wrote the
    `if` fields flat (leftValue / rightValue at the top level), n8n kept
    using the value inside conditions.conditions[0]. Moving the flat
    values into the condition repairs those workflows too.
    """
    if not nodes:
        return 0

    changed = 0
    for node in nodes:
        if not isinstance(node, dict):
            continue
        node_type = node.get("type")
        params = node.get("parameters")
        if not isinstance(params, dict):
            continue

        before = json.dumps(params, sort_keys=True)

        if node_type == "n8n-nodes-base.scheduleTrigger":
            interval_type = params.get("interval_type")
            interval_value = params.get("interval_value")

            if interval_type is None and interval_value is None:
                # No legacy keys: the rule is already in the modern format.
                if "rule" not in params:
                    params["rule"] = {"interval": [{"field": "hours", "hoursInterval": 1}]}
                    changed += 1
                continue

            params_new = build_schedule_trigger_params(
                interval_type=interval_type or "hours",
                interval_value=interval_value if interval_value not in (None, "") else 1,
                existing=params,
            )
            node["parameters"] = params_new

        elif node_type in ("n8n-nodes-base.if", "n8n-nodes-base.filter"):
            # A flat leftValue / rightValue means the value never reached
            # the condition n8n reads.
            flat = {k: params[k] for k in ("leftValue", "rightValue", "operation") if k in params}
            if flat:
                container = params.get("conditions")
                conditions = (container or {}).get("conditions") if isinstance(container, dict) else None
                if conditions and isinstance(conditions, list) and conditions:
                    condition = conditions[0]
                    if isinstance(condition, dict):
                        if "leftValue" in flat:
                            condition["leftValue"] = flat["leftValue"]
                        if "rightValue" in flat:
                            condition["rightValue"] = flat["rightValue"]
                        if "operation" in flat:
                            op = condition.get("operator") or {}
                            op["operation"] = flat["operation"]
                            condition["operator"] = op
                for k in flat:
                    params.pop(k, None)

        elif node_type == "n8n-nodes-base.code":
            # n8n reads the script from jsCode or pythonCode. A script
            # written to the flat `code` key is ignored and the node runs
            # empty.
            flat_code = params.get("code")
            if flat_code is not None:
                language = params.get("language") or "javaScript"
                is_python = str(language).lower() in ("python", "py", "python3")
                if is_python:
                    params["pythonCode"] = flat_code
                    params.pop("jsCode", None)
                else:
                    params["jsCode"] = flat_code
                    params.pop("pythonCode", None)
                params.pop("code", None)

        if json.dumps(node.get("parameters"), sort_keys=True) != before:
            changed += 1

    return changed
