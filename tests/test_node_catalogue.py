# -*- coding: utf-8 -*-
"""
The catalogue of the node types of the instance.

The add-on asks the instance which node types it has. The catalogue is
big, so it lives on the server. When the server cannot be reached, the
add-on keeps working with the types it knows.
"""
import os
import sys
import unittest
from unittest import mock

HERE = os.path.abspath(os.path.dirname(__file__))
BASE = os.path.abspath(os.path.join(HERE, "..", "addon", "globalPlugins", "accessible_n8n"))
sys.path.insert(0, BASE)

from node_catalogue import NodeTypeCatalogue, category_for


SAMPLE = {
    "types": [
        {"t": "n8n-nodes-base.postgres", "n": "Postgres", "g": "input",
         "dv": 2.8, "v": [2, 2.8], "c": ["postgres"],
         "o": [["operation", ["executeQuery", "insert", "update"]]]},
        {"t": "n8n-nodes-base.telegram", "n": "Telegram Bot", "g": "output",
         "dv": 1.2, "v": [1, 1.2], "c": ["telegramApi"],
         "o": [["resource", ["message", "chat"]]]},
        {"t": "n8n-nodes-base.httpRequest", "n": "HTTP Request", "g": "output",
         "dv": 4.5, "v": [4, 4.5], "c": [], "o": []},
        {"t": "n8n-nodes-base.if", "n": "If", "g": "transform",
         "dv": 2.4, "v": [1, 2, 2.4], "c": [], "o": []},
        {"t": "n8n-nodes-base.scheduleTrigger", "n": "Schedule Trigger",
         "g": "trigger,schedule", "dv": 1.2, "v": [1, 1.2], "c": [], "o": []},
        {"t": "n8n-nodes-base.mysql", "n": "MySQL", "g": "input",
         "dv": 2.4, "v": [1, 2.4], "c": ["mySql"], "o": []},
    ]
}


def load_sample(cat):
    """Put the sample in the catalogue without a server."""
    for entry in SAMPLE["types"]:
        cat.types[entry["t"]] = {
            "node_type": entry["t"],
            "name": entry["n"],
            "groups": entry["g"],
            "typeVersion": entry["dv"],
            "versions": entry["v"],
            "credentials": entry["c"],
            "operations": entry["o"],
        }
    cat.loaded = True
    cat.source = "test"


class Categories(unittest.TestCase):

    def setUp(self):
        self.cat = NodeTypeCatalogue()
        load_sample(self.cat)

    def test_a_database_is_a_database(self):
        self.assertEqual(self.cat.category_of("n8n-nodes-base.postgres"),
                         "Databases & Storage")
        self.assertEqual(self.cat.category_of("n8n-nodes-base.mysql"),
                         "Databases & Storage")

    def test_the_categories_have_the_nodes_of_the_instance(self):
        nodes = self.cat.nodes_in("Databases & Storage")
        self.assertEqual(len(nodes), 2)
        names = {n["name"] for n in nodes}
        self.assertEqual(names, {"Postgres", "MySQL"})

    def test_the_database_category_is_not_empty(self):
        # the built in catalogue has no database at all
        self.assertGreater(len(self.cat.nodes_in("Databases & Storage")), 0)

    def test_a_trigger_is_a_trigger(self):
        self.assertEqual(self.cat.category_of("n8n-nodes-base.scheduleTrigger"),
                         "Triggers")

    def test_an_if_is_logic(self):
        self.assertEqual(self.cat.category_of("n8n-nodes-base.if"),
                         "Logic & Flow Control")

    def test_the_names_of_the_addon_win(self):
        # the add-on calls the telegram node "Telegram Bot", with a
        # description written for the screen reader
        nodes = self.cat.nodes_in("Messaging & Notifications")
        tg = [n for n in nodes if n["node_type"] == "n8n-nodes-base.telegram"]
        self.assertTrue(tg)
        self.assertTrue(tg[0]["description"], "the description of the add-on was lost")

    def test_the_operations_come_from_the_instance(self):
        ops = self.cat.operation_values("n8n-nodes-base.postgres", "operation")
        self.assertEqual(ops, ["executeQuery", "insert", "update"])

    def test_an_unknown_property_has_no_operations(self):
        self.assertEqual(self.cat.operation_values("n8n-nodes-base.postgres", "nope"), [])


class CategoryGuessing(unittest.TestCase):

    def test_the_name_wins_over_the_group(self):
        # a database is in the group "input", but so are the forms
        self.assertEqual(category_for("n8n-nodes-base.postgres", "Postgres", "input"),
                         "Databases & Storage")

    def test_a_group_without_a_name_match(self):
        self.assertEqual(category_for("n8n-nodes-base.something", "Something", "trigger"),
                         "Triggers")

    def test_an_unknown_group(self):
        self.assertEqual(category_for("x.y", "Y", ""), "Custom / Community")


class WhenTheServerIsGone(unittest.TestCase):

    def test_the_addon_still_works(self):
        cat = NodeTypeCatalogue()
        ok = cat.load("http://127.0.0.1:1", "nothing", timeout=2)
        self.assertFalse(ok)
        self.assertIsNotNone(cat.error)
        self.assertFalse(cat.loaded)
        # the add-on falls back to the built in catalogue
        self.assertEqual(cat.types, {})

    def test_an_empty_answer_is_not_a_catalogue(self):
        cat = NodeTypeCatalogue()
        with mock.patch("urllib.request.urlopen") as m:
            m.return_value.__enter__.return_value.read.return_value = b'{"types": []}'
            ok = cat.load("http://example.invalid", "k")
        self.assertFalse(ok)


class VersionFromTheInstance(unittest.TestCase):

    def test_the_version_comes_from_the_instance(self):
        from workflow_builder import WorkflowBuilder
        cat = NodeTypeCatalogue()
        load_sample(cat)
        wb = WorkflowBuilder(name="t", catalogue=cat)
        node = wb.add_node("n8n-nodes-base.postgres")
        self.assertEqual(node.type_version, 2.8)

    def test_a_node_the_addon_knows_gets_the_version_of_the_instance_too(self):
        from workflow_builder import WorkflowBuilder
        cat = NodeTypeCatalogue()
        load_sample(cat)
        wb = WorkflowBuilder(name="t", catalogue=cat)
        node = wb.add_node("n8n-nodes-base.if")
        self.assertEqual(node.type_version, 2.4)

    def test_without_a_catalogue_the_builtin_version_is_used(self):
        from workflow_builder import WorkflowBuilder
        from node_catalog import get_node_definition
        expected = (get_node_definition("n8n-nodes-base.if") or {}).get("typeVersion", 1.0)
        wb = WorkflowBuilder(name="t")
        node = wb.add_node("n8n-nodes-base.if")
        self.assertEqual(node.type_version, expected)


if __name__ == "__main__":
    unittest.main()
