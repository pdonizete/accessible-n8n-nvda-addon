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
        number = 1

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
    """
    if not nodes:
        return 0

    changed = 0
    for node in nodes:
        if not isinstance(node, dict):
            continue
        if node.get("type") != "n8n-nodes-base.scheduleTrigger":
            continue

        params = node.get("parameters")
        if not isinstance(params, dict):
            continue

        before = json.dumps(params, sort_keys=True)

        interval_type = params.get("interval_type")
        interval_value = params.get("interval_value")

        if interval_type is None and interval_value is None:
            # No legacy keys: the rule is already in the modern format.
            if "rule" not in params:
                params["rule"] = {"interval": [{"field": "hours", "hoursInterval": 1}]}
                changed += 1
            continue

        new_params = build_schedule_trigger_params(
            interval_type=interval_type or "hours",
            interval_value=interval_value if interval_value not in (None, "") else 1,
            existing=params,
        )
        node["parameters"] = new_params

        if json.dumps(new_params, sort_keys=True) != before:
            changed += 1

    return changed
