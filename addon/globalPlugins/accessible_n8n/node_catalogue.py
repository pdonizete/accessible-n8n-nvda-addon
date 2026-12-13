# -*- coding: utf-8 -*-
"""
The catalogue of the node types of the instance.

The n8n instance knows every node type it has, with every version and
every choice of every property. The catalogue is big, so it lives on the
server and the add-on asks for it.

The add-on keeps its own catalogue too, with the names and the
descriptions written for the screen reader. The two are joined: the
names of the add-on win, the catalogue of the instance fills in the
rest.

When the server cannot be reached, the catalogue of the add-on is used
alone, so the add-on keeps working with the types it knows.
"""

import json
import urllib.request
import urllib.error
from typing import Dict, Any, List, Optional

try:
    from .node_catalog import NODE_DEFINITIONS, NODE_CATEGORIES
except (ImportError, ValueError):
    from node_catalog import NODE_DEFINITIONS, NODE_CATEGORIES


# The groups of n8n, mapped to the categories of the add-on.
GROUP_CATEGORIES = {
    "trigger": "Triggers",
    "schedule": "Triggers",
    "input": "Databases & Storage",
    "transform": "Data Transformation",
    "output": "Actions & HTTP",
    "organization": "Messaging & Notifications",
}

# The groups of n8n do not tell everything. A node that talks to a
# service of the user belongs to its own category.
NAME_CATEGORIES = {
    "postgresql": "Databases & Storage",
    "postgres": "Databases & Storage",
    "mysql": "Databases & Storage",
    "mongodb": "Databases & Storage",
    "redis": "Databases & Storage",
    "sqlite": "Databases & Storage",
    "elasticsearch": "Databases & Storage",
    "supabase": "Databases & Storage",
    "airtable": "Databases & Storage",
    "notion": "Databases & Storage",
    "telegram": "Messaging & Notifications",
    "discord": "Messaging & Notifications",
    "slack": "Messaging & Notifications",
    "email": "Messaging & Notifications",
    "sms": "Messaging & Notifications",
    "twilio": "Messaging & Notifications",
    "whatsapp": "Messaging & Notifications",
    "openai": "AI & LLM Services",
    "anthropic": "AI & LLM Services",
    "gemini": "AI & LLM Services",
    "ollama": "AI & LLM Services",
    "langchain": "AI & LLM Services",
    "vectorstore": "AI & LLM Services",
    "if": "Logic & Flow Control",
    "switch": "Logic & Flow Control",
    "filter": "Logic & Flow Control",
    "splitinbatches": "Logic & Flow Control",
    "merge": "Logic & Flow Control",
    "wait": "Logic & Flow Control",
    "noop": "Logic & Flow Control",
    "set": "Data Transformation",
    "code": "Data Transformation",
    "itemlists": "Data Transformation",
    "html": "Data Transformation",
    "converttofile": "Data Transformation",
    "extractfromfile": "Data Transformation",
    "readwritefile": "Data Transformation",
    "httpRequest": "Actions & HTTP",
    "httprequest": "Actions & HTTP",
    "respondtowebhook": "Actions & HTTP",
    "executecommand": "Actions & HTTP",
    "executeworkflow": "Actions & HTTP",
    "webhook": "Triggers",
    "scheduleTrigger": "Triggers",
    "manualtrigger": "Triggers",
    "errortrigger": "Triggers",
}


def category_for(node_type: str, display_name: str, groups: str) -> str:
    """
    The category a node belongs to.

    The name of the node tells more than the group of n8n: a group
    "input" holds the databases, but it also holds the files and the
    forms, and those are not databases.
    """
    short = node_type.split(".")[-1].lower()
    for needle, category in NAME_CATEGORIES.items():
        if needle.lower() in short:
            return category

    for group in groups.split(","):
        group = group.strip()
        if group in GROUP_CATEGORIES:
            return GROUP_CATEGORIES[group]

    return "Custom / Community"


class NodeTypeCatalogue:
    """
    The node types of the instance, with the names of the add-on.
    """

    def __init__(self) -> None:
        self.types: Dict[str, Dict[str, Any]] = {}
        self.loaded = False
        self.error: Optional[str] = None
        self.source: str = "built in"

    # ------------------------------------------------------------------
    # loading
    # ------------------------------------------------------------------
    def load(self, base_url: str = "", api_key: str = "", timeout: int = 20) -> bool:
        """
        Ask the instance for its catalogue. Returns True when it worked.
        """
        if not base_url:
            self.error = "no address of the instance"
            return False

        url = base_url.rstrip("/") + "/api/v1/node-types"
        headers = {"Accept": "application/json", "User-Agent": "Accessible-n8n-NVDA-Addon/1.0.0"}
        if api_key:
            headers["X-N8N-API-KEY"] = api_key

        req = urllib.request.Request(url=url, headers=headers, method="GET")
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as err:
            self.error = "the instance answered %s" % err.code
            return False
        except Exception as err:
            self.error = str(err)
            return False

        raw_types = payload.get("types") or []
        if not raw_types:
            self.error = "the instance sent an empty catalogue"
            return False

        self.types = {}
        for entry in raw_types:
            node_type = entry.get("t")
            if not node_type:
                continue
            self.types[node_type] = {
                "node_type": node_type,
                "name": entry.get("n") or node_type.split(".")[-1],
                "groups": entry.get("g") or "",
                "typeVersion": entry.get("dv") or 1.0,
                "versions": entry.get("v") or [],
                "credentials": entry.get("c") or [],
                "operations": entry.get("o") or [],
            }

        self.loaded = True
        self.error = None
        self.source = "instance"
        return True

    # ------------------------------------------------------------------
    # reading
    # ------------------------------------------------------------------
    def categories(self) -> List[str]:
        """Every category that has at least one node."""
        found = set()
        for node_type in self.types:
            found.add(self.category_of(node_type))
        for category in NODE_CATEGORIES:
            found.add(category)
        return [c for c in NODE_CATEGORIES if c in found] + sorted(
            c for c in found if c not in NODE_CATEGORIES
        )

    def category_of(self, node_type: str) -> str:
        entry = self.types.get(node_type)
        if not entry:
            return "Custom / Community"
        local = NODE_DEFINITIONS.get(node_type)
        if local and local.get("category"):
            return local["category"]
        return category_for(node_type, entry.get("name", ""), entry.get("groups", ""))

    def nodes_in(self, category: str) -> List[Dict[str, Any]]:
        """Every node of a category, with the fields the add-on shows."""
        result = []
        for node_type, entry in self.types.items():
            if self.category_of(node_type) != category:
                continue
            local = NODE_DEFINITIONS.get(node_type, {})
            item = {
                "node_type": node_type,
                "name": local.get("name") or entry.get("name"),
                "description": local.get("description", ""),
                "category": category,
                "typeVersion": entry.get("typeVersion", 1.0),
                "versions": entry.get("versions", []),
                "credentials": entry.get("credentials", []),
                "operations": entry.get("operations", []),
                "fields": local.get("fields", []),
                "defaultParameters": local.get("defaultParameters", {}),
            }
            result.append(item)
        result.sort(key=lambda i: (i["name"] or "").lower())
        return result

    def definition_of(self, node_type: str) -> Optional[Dict[str, Any]]:
        """
        The definition of a node type, joined with what the add-on knows.
        """
        local = NODE_DEFINITIONS.get(node_type)
        entry = self.types.get(node_type)
        if not local and not entry:
            return None
        if local:
            return local
        return {
            "name": (entry or {}).get("name"),
            "category": self.category_of(node_type),
            "description": "",
            "typeVersion": (entry or {}).get("typeVersion", 1.0),
            "defaultParameters": {},
            "fields": [],
            "operations": (entry or {}).get("operations", []),
        }

    def operations_of(self, node_type: str) -> List[List[Any]]:
        """The choices of the properties of a node: its operations."""
        entry = self.types.get(node_type)
        if not entry:
            return []
        return entry.get("operations", [])

    def operation_values(self, node_type: str, property_name: str) -> List[str]:
        """The choices of one property of a node."""
        for name, values in self.operations_of(node_type):
            if name == property_name:
                return list(values)
        return []
