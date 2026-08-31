# -*- coding: utf-8 -*-
"""Unit tests for TemplateManager and Custom Template Creator."""

import unittest
import sys
import os
import tempfile

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "addon", "globalPlugins", "accessible_n8n")))

from template_manager import TemplateManager, BUILTIN_TEMPLATES
from workflow_builder import WorkflowBuilder


class TestTemplateManager(unittest.TestCase):

    def setUp(self):
        self.temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".json")
        self.temp_file.close()
        self.mgr = TemplateManager(custom_templates_file=self.temp_file.name)

    def tearDown(self):
        if os.path.exists(self.temp_file.name):
            try:
                os.remove(self.temp_file.name)
            except Exception:
                pass

    def test_builtin_templates_exist(self):
        all_tpls = self.mgr.list_all_templates()
        self.assertGreaterEqual(len(all_tpls), len(BUILTIN_TEMPLATES))
        
        # Check specific template presence
        sched_tpl = self.mgr.get_template("template_scheduled_api_sync")
        self.assertIsNotNone(sched_tpl)
        self.assertEqual(sched_tpl["category"], "Scheduled Sync & Polling")

    def test_instantiate_template(self):
        wf = self.mgr.instantiate_template("template_webhook_data_processor", new_name="My Ingestion")
        self.assertIsNotNone(wf)
        self.assertEqual(wf.name, "My Ingestion")
        self.assertGreaterEqual(len(wf.nodes), 3)

    def test_create_and_delete_custom_template(self):
        builder = WorkflowBuilder(name="Custom Flow")
        builder.add_node("n8n-nodes-base.webhook", "Hook")
        builder.add_node("n8n-nodes-base.telegram", "Telegram Alert")
        builder.connect_nodes("Hook", "Telegram Alert")

        custom_tpl = self.mgr.create_custom_template_from_workflow(
            workflow_builder=builder,
            template_name="My Custom Alert Template",
            category="Custom Messaging",
            description="Alerts to telegram"
        )
        self.assertIn(custom_tpl["id"], [t["id"] for t in self.mgr.custom_templates])

        # Test listing
        all_tpls = self.mgr.list_all_templates(category_filter="Custom Messaging")
        self.assertEqual(len(all_tpls), 1)
        self.assertEqual(all_tpls[0]["name"], "My Custom Alert Template")

        # Test delete
        deleted = self.mgr.delete_custom_template(custom_tpl["id"])
        self.assertTrue(deleted)
        self.assertEqual(len(self.mgr.custom_templates), 0)


if __name__ == "__main__":
    unittest.main()
