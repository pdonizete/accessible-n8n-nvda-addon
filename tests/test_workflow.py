# -*- coding: utf-8 -*-
"""Unit tests for WorkflowBuilder and Node data models."""

import unittest
import sys
import os

# Add addon directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "addon", "globalPlugins", "accessible_n8n")))

from workflow_builder import WorkflowBuilder, Node


class TestWorkflowBuilder(unittest.TestCase):

    def setUp(self):
        self.builder = WorkflowBuilder(name="Test Automation Flow")

    def test_add_and_get_node(self):
        node = self.builder.add_node("n8n-nodes-base.webhook", name="Webhook Trigger")
        self.assertEqual(node.name, "Webhook Trigger")
        self.assertEqual(len(self.builder.nodes), 1)
        self.assertEqual(self.builder.get_node("Webhook Trigger"), node)

    def test_connect_nodes(self):
        n1 = self.builder.add_node("n8n-nodes-base.scheduleTrigger", name="Schedule")
        n2 = self.builder.add_node("n8n-nodes-base.httpRequest", name="HTTP Request")
        
        success = self.builder.connect_nodes("Schedule", "HTTP Request")
        self.assertTrue(success)

        incoming, outgoing = self.builder.get_node_connections("Schedule")
        self.assertEqual(len(incoming), 0)
        self.assertEqual(len(outgoing), 1)
        self.assertEqual(outgoing[0]["target_node"], "HTTP Request")

        inc_target, out_target = self.builder.get_node_connections("HTTP Request")
        self.assertEqual(len(inc_target), 1)
        self.assertEqual(inc_target[0]["source_node"], "Schedule")

    def test_disconnect_nodes(self):
        self.builder.add_node("n8n-nodes-base.scheduleTrigger", name="Node A")
        self.builder.add_node("n8n-nodes-base.httpRequest", name="Node B")
        self.builder.connect_nodes("Node A", "Node B")
        
        removed = self.builder.disconnect_nodes("Node A", "Node B")
        self.assertTrue(removed)
        _, outgoing = self.builder.get_node_connections("Node A")
        self.assertEqual(len(outgoing), 0)

    def test_remove_node_cleans_connections(self):
        self.builder.add_node("n8n-nodes-base.webhook", name="Start")
        self.builder.add_node("n8n-nodes-base.code", name="Middle")
        self.builder.add_node("n8n-nodes-base.respondToWebhook", name="End")

        self.builder.connect_nodes("Start", "Middle")
        self.builder.connect_nodes("Middle", "End")

        # Remove middle node
        self.builder.remove_node("Middle")
        self.assertEqual(len(self.builder.nodes), 2)
        _, start_out = self.builder.get_node_connections("Start")
        self.assertEqual(len(start_out), 0)
        end_in, _ = self.builder.get_node_connections("End")
        self.assertEqual(len(end_in), 0)

    def test_readable_summary(self):
        self.builder.add_node("n8n-nodes-base.webhook", name="Hook")
        self.builder.add_node("n8n-nodes-base.code", name="Transformer")
        self.builder.connect_nodes("Hook", "Transformer")

        summary = self.builder.get_readable_summary()
        self.assertIn("Total Nodes: 2", summary)
        self.assertIn("[Hook] -> [Transformer]", summary)

    def test_serialization_roundtrip(self):
        self.builder.add_node("n8n-nodes-base.manualTrigger", name="Start", parameters={"test": True})
        self.builder.add_node("n8n-nodes-base.set", name="Set Data", parameters={"mode": "manual"})
        self.builder.connect_nodes("Start", "Set Data")

        payload = self.builder.to_dict()
        self.assertEqual(payload["name"], "Test Automation Flow")
        self.assertEqual(len(payload["nodes"]), 2)

        restored = WorkflowBuilder.from_dict(payload)
        self.assertEqual(restored.name, "Test Automation Flow")
        self.assertEqual(len(restored.nodes), 2)
        self.assertEqual(restored.nodes[0].name, "Start")


if __name__ == "__main__":
    unittest.main()
